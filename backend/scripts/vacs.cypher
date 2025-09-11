// -----------------------
// PARAMETERS (edit here)
// -----------------------
:param files => ["file:///vacancies_test.json"]
:param batchSize => 500
:param parallel => false
:param retries => 2

// ======================================================================
// SCHEMA: constraints & indexes  (safe to re-run)
// ======================================================================

// Core uniqueness
CREATE CONSTRAINT vacancy_url IF NOT EXISTS
FOR (v:Vacancy) REQUIRE v.url IS UNIQUE;

CREATE CONSTRAINT employer_org_name IF NOT EXISTS
FOR (e:Employer) REQUIRE e.org_name IS UNIQUE;

// Term nodes uniqueness by normalized form
CREATE CONSTRAINT hskill_name_norm IF NOT EXISTS
FOR (n:Hard_skill) REQUIRE n.name_norm IS UNIQUE;

CREATE CONSTRAINT sskill_name_norm IF NOT EXISTS
FOR (n:Soft_skill) REQUIRE n.name_norm IS UNIQUE;

CREATE CONSTRAINT tool_name_norm IF NOT EXISTS
FOR (n:Tool) REQUIRE n.name_norm IS UNIQUE;

CREATE CONSTRAINT keyword_name_norm IF NOT EXISTS
FOR (n:Keyword) REQUIRE n.name_norm IS UNIQUE;

// ======================================================================
// IMPORT (idempotent): streams ALL files listed in $files
// Requirements: apoc.import.file.enabled=true and files under import/
// ======================================================================

CALL apoc.periodic.iterate(
  // -------------------- SOURCE --------------------
  '
  UNWIND $files AS f
  CALL apoc.load.json(f) YIELD value AS job
  RETURN job
  ',

  // -------------------- PROCESS -------------------
  '
  // 1) VACANCY ----------------------------------------------------------
  MERGE (v:Vacancy {url: job.url})
  ON CREATE SET v.createdAt = datetime()
  SET
    v.role                 = job.job_info.role,
    v.grade                = job.job_info.grade,
    v.location             = job.job_info.location,
    v.salary_from          = toInteger(coalesce(job.job_info.salary_from, 0)),
    v.salary_to            = toInteger(coalesce(job.job_info.salary_to, 0)),
    v.currency             = job.job_info.currency,
    v.work_type            = job.job_info.work_type,
    v.work_place           = job.job_info.work_place,
    v.description          = job.job_info.description,
    // v.description_embedding   = v.description_embedding      // (leave as-is; set later if you compute)
    v.full_requirements    = job.requirements.full_requirements,
    // v.full_requirements_embeddings = v.full_requirements_embeddings // (leave as-is; set later)
    v.education_lvl        = job.requirements.education_lvl,
    v.experience           = job.requirements.experience,
    v.published_at         = CASE WHEN job.metadata.published_iso IS NULL
                                  THEN v.published_at ELSE datetime(job.metadata.published_iso) END

  // 2) EMPLOYER (primary key: org_name) --------------------------------
  WITH v, job,
       trim(coalesce(job.employer_info.org_name, "")) AS org_raw
  FOREACH (_ IN CASE WHEN org_raw <> "" THEN [1] ELSE [] END |
    MERGE (e:Employer {org_name: org_raw})
    ON CREATE SET e.org_description = job.employer_info.org_description
    // Merge/union working_benefits across multiple vacancies from same employer
    SET e.working_benefits =
        apoc.coll.toSet(
          coalesce(e.working_benefits, []) +
          coalesce(job.employer_info.working_benefits, [])
        )
    MERGE (v)-[:POSTED_BY]->(e)
  )

  // 3) NORMALIZE & DEDUP ARRAYS PER VACANCY ----------------------------
  WITH v, job
  WITH v,
       coalesce(job.requirements.hard_skills, []) AS hard,
       coalesce(job.requirements.soft_skills, []) AS soft,
       coalesce(job.requirements.tools, [])       AS tools,
       coalesce(job.metadata.keywords, [])        AS keys

  // helper: normalization (lowercase + collapse whitespace)
  WITH v,
       [x IN apoc.coll.toSet(hard)  | {name:trim(x), name_norm:toLower(apoc.text.replace(trim(x),"\\s+"," "))}] AS H,
       [x IN apoc.coll.toSet(soft)  | {name:trim(x), name_norm:toLower(apoc.text.replace(trim(x),"\\s+"," "))}] AS S,
       [x IN apoc.coll.toSet(tools) | {name:trim(x), name_norm:toLower(apoc.text.replace(trim(x),"\\s+"," "))}] AS T,
       [x IN apoc.coll.toSet(keys)  | {name:trim(x), name_norm:toLower(apoc.text.replace(trim(x),"\\s+"," "))}] AS K

  // 4) HARD SKILLS ------------------------------------------------------
  UNWIND H AS hs
  WITH v, hs, S, T, K
  WHERE hs.name_norm <> ""
  MERGE (h:Hard_skill {name_norm: hs.name_norm})
  ON CREATE SET h.name = hs.name
  MERGE (v)-[:REQUIRES_HARD_SKILL]->(h)
  WITH v, S, T, K

  // 5) SOFT SKILLS ------------------------------------------------------
  UNWIND S AS ss
  WITH v, ss, T, K
  WHERE ss.name_norm <> ""
  MERGE (s:Soft_skill {name_norm: ss.name_norm})
  ON CREATE SET s.name = ss.name
  MERGE (v)-[:REQUIRES_SOFT_SKILL]->(s)
  WITH v, T, K

  // 6) TOOLS ------------------------------------------------------------
  UNWIND T AS tl
  WITH v, tl, K
  WHERE tl.name_norm <> ""
  MERGE (t:Tool {name_norm: tl.name_norm})
  ON CREATE SET t.name = tl.name
  MERGE (v)-[:USES_TOOL]->(t)
  WITH v, K

  // 7) KEYWORDS (from metadata.keywords) --------------------------------
  UNWIND K AS kw
  WITH v, kw
  WHERE kw.name_norm <> ""
  MERGE (k:Tool {name_norm: kw.name_norm})
  ON CREATE SET k.name = kw.name
  MERGE (v)-[:HAS_KEYWORD]->(k)
  ',

  {params:{files:$files}, batchSize:$batchSize, parallel:$parallel, retries:$retries}
);

// ======================================================================
// QUICK CHECKS (optional)
// ======================================================================
MATCH (v:Vacancy) RETURN count(v) AS vacancies;
MATCH (e:Employer) RETURN count(e) AS employers;
MATCH (:Vacancy)-[:REQUIRES_HARD_SKILL]->(:Hard_skill) RETURN count(*) AS hard_edges;
MATCH (:Vacancy)-[:REQUIRES_SOFT_SKILL]->(:Soft_skill) RETURN count(*) AS soft_edges;
MATCH (:Vacancy)-[:USES_TOOL]->(:Tool) RETURN count(*) AS tool_edges;
MATCH (:Vacancy)-[:HAS_KEYWORD]->(:Keyword) RETURN count(*) AS keyword_edges;
