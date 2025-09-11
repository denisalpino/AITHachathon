// ================================================================
// Term embeddings (128-dim) with GDS Node2Vec + vector indexes
// Labels covered: Hard_skill, Soft_skill, Tool, Keyword
// Property written: name_norm_embedding (List<Float>[128])
// ================================================================

// ---------- Parameters (tweak if needed) ----------
:param graphName => 'terms_cooccur'
:param dim => 128

// Optional Node2Vec hyperparams (sane defaults)
:param walkLength => 80
:param iterations => 10
:param returnFactor => 1.0
:param inOutFactor => 1.0
:param concurrency => 4

// ---------- (Re)project the term–term co-occurrence graph ----------
// We connect terms that appear on the SAME vacancy.
// Edge weight = number of co-occurrences (undirected).

CALL gds.graph.exists($graphName) YIELD exists
WITH $graphName AS graphName, exists
WHERE exists
CALL gds.graph.drop(graphName) YIELD graphName AS droppedGraph
RETURN droppedGraph;


// Create a Cypher projection with terms as nodes and co-occurrence as edges
// Terms that co-occur on a vacancy -> weighted, undirected edges
MATCH (v:Vacancy)
MATCH (v)-[:REQUIRES_HARD_SKILL|REQUIRES_SOFT_SKILL|USES_TOOL|HAS_KEYWORD]->(t1)
MATCH (v)-[:REQUIRES_HARD_SKILL|REQUIRES_SOFT_SKILL|USES_TOOL|HAS_KEYWORD]->(t2)
WHERE id(t1) < id(t2)   // symmetry break for undirected pairs
WITH t1 AS source, t2 AS target, count(*) AS weight

WITH gds.graph.project(
  $graphName,                 // e.g. 'terms_cooccur'
  source,                     // source node (a term)
  target,                     // target node (a term)
  {
    // keep labels for multi-label node set
    sourceNodeLabels: labels(source),
    targetNodeLabels: labels(target),

    // project the aggregated weight onto the relationship
    relationshipProperties: { weight: weight }
  },
  {
    // treat all projected relationships as undirected
    undirectedRelationshipTypes: ['*']
  }
) AS g
RETURN g.graphName AS graph, g.nodeCount AS nodes, g.relationshipCount AS rels;

// ---------- Compute & WRITE Node2Vec embeddings to the store ----------
CALL gds.node2vec.write(
  $graphName,
  {
    embeddingDimension: $dim,
    walkLength: $walkLength,
    iterations: $iterations,
    returnFactor: $returnFactor,
    inOutFactor: $inOutFactor,
    // Use edge weights from co-occurrence counts
    relationshipWeightProperty: 'weight',
    // Write directly onto the DB nodes:
    writeProperty: 'name_norm_embedding',
    concurrency: $concurrency
  }
)
YIELD nodePropertiesWritten, computeMillis, writeMillis;

// Optional: free memory
CALL gds.graph.drop($graphName);

// ---------- Vector indexes (cosine, 128-d) for each label ----------
// Safe to re-run; IF NOT EXISTS prevents duplicates

CREATE VECTOR INDEX hard_skill_name_norm_embedding IF NOT EXISTS
FOR (n:Hard_skill) ON (n.name_norm_embedding)
OPTIONS {
  indexConfig: {
    `vector.dimensions`: $dim,
    `vector.similarity_function`: 'cosine'
  }
};

CREATE VECTOR INDEX soft_skill_name_norm_embedding IF NOT EXISTS
FOR (n:Soft_skill) ON (n.name_norm_embedding)
OPTIONS {
  indexConfig: {
    `vector.dimensions`: $dim,
    `vector.similarity_function`: 'cosine'
  }
};

CREATE VECTOR INDEX tool_name_norm_embedding IF NOT EXISTS
FOR (n:Tool) ON (n.name_norm_embedding)
OPTIONS {
  indexConfig: {
    `vector.dimensions`: $dim,
    `vector.similarity_function`: 'cosine'
  }
};

CREATE VECTOR INDEX keyword_name_norm_embedding IF NOT EXISTS
FOR (n:Keyword) ON (n.name_norm_embedding)
OPTIONS {
  indexConfig: {
    `vector.dimensions`: $dim,
    `vector.similarity_function`: 'cosine'
  }
};

// ---------- Quick sanity checks ----------
MATCH (n:Hard_skill) WHERE n.name_norm_embedding IS NOT NULL RETURN count(n) AS hard_with_vecs;
MATCH (n:Soft_skill) WHERE n.name_norm_embedding IS NOT NULL RETURN count(n) AS soft_with_vecs;
MATCH (n:Tool)       WHERE n.name_norm_embedding IS NOT NULL RETURN count(n) AS tools_with_vecs;
MATCH (n:Keyword)    WHERE n.name_norm_embedding IS NOT NULL RETURN count(n) AS keywords_with_vecs;
