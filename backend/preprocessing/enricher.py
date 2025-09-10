"""
Vacancy Extractor Agent.

This module provides functionality to process job vacancy data using a language model.
It defines Pydantic models to structure vacancy-related information and includes
a VacancyProcessor class to interface with an LLM for extracting structured details from
raw job descriptions. The module also provides the JSONDataProcessor class that loads raw JSON
vacancies, applies LLM-driven enrichment in batches with checkpointing and progress tracking,
and finally saves the processed vacancies.

The key components are:
- VacancyData: A Pydantic model that defines the schema for the enriched vacancy data.
- VacancyProcessor: Responsible for constructing prompts, sending batch requests to the LLM via
  the VLLMOpenAI client, and parsing model responses into VacancyData.
- JSONDataProcessor: Handles the complete processing pipeline of reading raw vacancy data,
  enriching it using VacancyProcessor, saving intermediate checkpoints, and outputting the final
  results.

Logging, batching, error handling, and retry strategies are implemented to ensure robust
processing of vacancy data.
"""

import asyncio
import json
import time
from enum import Enum
from pathlib import Path
from typing import Any

import orjson
from langchain_community.llms.vllm import VLLMOpenAI
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from tqdm import tqdm

from core.logging import setup_logger
from core.settings import settings  # noqa


# Doesn't need  to document because it will increase number of tokens
class GradeEnum(str, Enum):  # noqa: D101
    INTERN = "Стажер"
    JUNIOR = "Младший специалист"
    MIDDLE = "Средний специалист"
    SENIOR = "Старший специалист"
    LEAD = "Руководитель"


# Doesn't need  to document because it will increase number of tokens
class VacancyData(BaseModel):  # noqa: D101
    hard_skills: list[str] | None = Field(default=None)
    soft_skills: list[str] | None = Field(default=None)
    grade: GradeEnum | None = Field(default=None)
    org_description: str | None = Field(default=None)
    keywords: list[str] | None = Field(default=None)
    working_benefits: list[str] | None = Field(default=None)
    functions: list[str] | None = Field(default=None)
    optional: list[str] | None = Field(default=None)
    tools: list[str] | None = Field(default=None)


class VacancyProcessor:
    """
    Processes job vacancies using LLM to extract structured information.

    This class handles communication with the language model, prompt construction,
    and parsing of responses into structured data.

    Attributes:
        llm (VLLMOpenAI): Language model client for processing.
        parser (PydanticOutputParser): Parser for LLM responses.
        format_instructions (str): Format instructions for the LLM.
        logger (Logger): Async logger instance.
    """

    SYSTEM_PROMPT = (
        "Ты профессиональный HR-специалист. Извлеки структурированную информацию из текста вакансии.\n\n"  # noqa: E501
        "Извлеки следующую информацию:\n"
        "- Требуемые hard skills (максимум 5) - специальные навыки, отражающие умения и знания (не путать с инструментами)\n"  # noqa: E501
        "- Требуемые soft skills (максимум 5) - личностные качества\n"
        "- Грейд (только если явно указан или логически следует): Стажер, Младший специалист, Средний специалист, Старший специалист, Руководитель или null (если вакансия не подразумевает грейд)\n"  # noqa: E501
        "- Краткое описание компании (если явно упомянуто или null)\n"
        "- Точные ключевые слова (максимум 5), отражающие вакансию\n"
        "- Объективные преимущества работы (не путать с условиями) в компании на вакансии (если явно упомянуты, максимум 5, иначе - null)\n"  # noqa: E501
        "- Должностные обязанности, отражающие типичные действия и зоны ответственности (если явно упомянуты, максимум 5, иначе - null)\n"  # noqa: E501
        "- Дополнительные необязательные навыки/знания, которые будут плюсом (если явно упомянуты, максимум 5, иначе - null)\n"  # noqa: E501
        "- Инструменты, которыми должен владеть кандидат (например, станок ЧПУ, AutoCAD, Excel, Word, LangChain, токарный станок, кассовый аппарат)\n\n"  # noqa: E501
        "Извлекай только явно указанную информацию. Если данные отсутствуют, укажи null.\n"
        "Каждый элемент должен быть КРАТКИМ и ЛАКОНИЧНЫМ.\n"
        "Форматируй ответ строго согласно схеме."
    )

    def __init__(
        self,
        model: str = "qwen3-4b-gptq",
        base_url: str = "http://localhost:8000/v1",
        api_key: str = "EMPTY",
        batch_size: int = 10,
        top_p: float = 0.95,
        temperature: float = 0.1,
        max_tokens: int = 1536,
        logger: Any = None,  # noqa: ANN401
    ):
        """
        Initialize the VacancyProcessor.

        Args:
            model (str): Serve name of the language model to use.
            base_url (str): Base URL for the LLM API.
            api_key (str): Any string value for compatibility with OpenAI API.
            batch_size (int): Number of items to process in a single batch.
            top_p (int): Number of items to process in a single batch.
            temperature (int): Number of items to process in a single batch.
            max_tokens (int): Maximum number of tokens for generation.
            logger (Logger): Async logger instance.

        Notes:
            In the VLLMOpenAI wrapper, `max_tokens` means `max_completion_tokens`
        """
        self.logger = logger
        self.llm = VLLMOpenAI(
            model=model,
            base_url=base_url,
            api_key=api_key,
            top_p=top_p,
            temperature=temperature,
            batch_size=batch_size,
            max_tokens=max_tokens,
        )
        self.parser = PydanticOutputParser(pydantic_object=VacancyData)
        self.format_instructions = self.parser.get_format_instructions()

    def _build_prompt(self, description: str) -> str:
        """
        Construct the prompt for the language model.

        Args:
            description (str): Job description text.

        Returns:
            str: Formatted prompt for the LLM.
        """
        return (
            f"<|im_start|>system\n{self.SYSTEM_PROMPT}\n{self.format_instructions}<|im_end|>"
            f"<|im_start|>user\n{description}<|im_end|>\n"
            f"<|im_start|>assistant\n"
        )

    async def process_batch(self, descriptions: list[str]) -> list[VacancyData | None]:
        """
        Process a batch of job descriptions.

        Args:
            descriptions (list[str]): List of job description texts.

        Returns:
            list[Optional[VacancyData]]: List of parsed results or None for failed parses.
        """
        prompts = [self._build_prompt(desc) for desc in descriptions]
        results = []
        # try logic for batch processing
        try:
            responses = await self.llm.abatch(prompts)  # type: ignore
            results = []

            for response in responses:
                try:
                    # TODO: Here can occur potential hidden bugs when generated answer was
                    # more than `max_tokens`, and was cut off but  .parse() ignore such cases
                    results.append(self.parser.parse(response))
                except Exception as e:
                    await self.logger.error(f"Structured output parsing error: {e}")
                    # Create an empty result with all fields set to None
                    results.append(VacancyData())

            return results

        except Exception as e:
            await self.logger.error(f"Batch processing failed: {e}")
            # Return None for all items in batch to indicate complete failure
            return [None for _ in prompts]


class JSONDataProcessor:
    """
    Manages the processing of JSON vacancy data.

    This class coordinates the overall processing workflow, handling checkpoints
    and saving intermediate results for JSON data.
    """

    def __init__(
        self,
        input_path: Path,
        output_path: Path,
        checkpoint_path: Path,
        batch_size: int = 10,
        save_interval: int = 10,
        logger: Any = None,  # noqa: ANN401
        **kwargs,  # noqa: ANN003
    ):
        """
        Initialize the JSONDataProcessor.

        Args:
            input_path (Path): Path to the input JSON file.
            output_path (Path): Path to save the output JSON file.
            checkpoint_path (Path): Path to the checkpoint file.
            batch_size (int): Number of items to process in each batch.
            max_retries (int): Maximum number of retries for failed processing.
            save_interval (int): Number of batches after which a checkpoint occurs.
            logger (Logger): Async logger instance.
            **kwargs: Arguments for `VacancyProcessor`.
        """
        self.input_path = input_path
        self.output_path = output_path
        self.checkpoint_path = checkpoint_path
        self.batch_size = batch_size
        self.save_interval = save_interval
        self.logger = logger
        self.processor = VacancyProcessor(batch_size=batch_size, logger=logger, **kwargs)
        self.batch_times = []  # Track processing times for each batch
        self.data = self._load_data()
        self._initialize_fields()

    def _load_data(self) -> list[dict[str, Any]]:
        """Load JSON data from file efficiently."""
        with open(self.input_path, "rb") as f:
            return orjson.loads(f.read())

    async def _save_data(self) -> None:
        """Save processed data to JSON file efficiently."""
        # Создаем временный файл для атомарной записи
        temp_file = self.output_path.with_suffix(".tmp")

        try:
            # Используем orjson для более быстрой сериализации
            with open(temp_file, "wb") as f:
                f.write(
                    orjson.dumps(self.data, option=orjson.OPT_INDENT_2 | orjson.OPT_SERIALIZE_NUMPY)
                )

            # Атомарно заменяем старый файл новым
            if self.output_path.exists():
                self.output_path.unlink()
            temp_file.rename(self.output_path)

        except Exception as e:
            await self.logger.error(f"Error saving data: {e}")
            if temp_file.exists():
                temp_file.unlink()
            raise

    async def _load_checkpoint(self) -> dict[str, Any]:
        """
        Load checkpoint data from file.

        Returns:
            dict[str, Any]: Checkpoint data containing processed and failed indices.
        """
        if self.checkpoint_path.exists():
            try:
                with open(self.checkpoint_path, "rb") as f:
                    return orjson.loads(f.read())
            except json.JSONDecodeError:
                await self.logger.warning("Checkpoint file corrupted, starting from scratch")
        return {"processed_indices": [], "failed_indices": []}

    async def _save_checkpoint(self, checkpoint: dict[str, Any]) -> None:
        """
        Save checkpoint data to file.

        Args:
            checkpoint (dict[str, Any]): Checkpoint data to save.
        """
        temp_file = self.checkpoint_path.with_suffix(".tmp")

        try:
            with open(temp_file, "wb") as f:
                f.write(
                    orjson.dumps(
                        checkpoint, option=orjson.OPT_INDENT_2 | orjson.OPT_SERIALIZE_NUMPY
                    )
                )

            if self.checkpoint_path.exists():
                self.checkpoint_path.unlink()
            temp_file.rename(self.checkpoint_path)

        except Exception as e:
            await self.logger.error(f"Error saving checkpoint: {e}")
            if temp_file.exists():
                temp_file.unlink()
            raise

    def _initialize_fields(self) -> None:  # noqa: C901
        """Initialize all required fields with None values if they don't exist."""
        for vacancy in self.data:
            # Initialize requirements fields
            if "requirements" not in vacancy:
                vacancy["requirements"] = {}
            for field in ["hard_skills", "soft_skills", "optional", "tools"]:
                if field not in vacancy["requirements"]:
                    vacancy["requirements"][field] = None

            # Initialize job_info fields
            if "job_info" not in vacancy:
                vacancy["job_info"] = {}
            for field in ["grade", "functions"]:
                if field not in vacancy["job_info"]:
                    vacancy["job_info"][field] = None

            # Initialize employer_info fields
            if "employer_info" not in vacancy:
                vacancy["employer_info"] = {}
            for field in ["org_description", "working_benefits"]:
                if field not in vacancy["employer_info"]:
                    vacancy["employer_info"][field] = None

            # Initialize metadata fields
            if "metadata" not in vacancy:
                vacancy["metadata"] = {}
            if "keywords" not in vacancy["metadata"]:
                vacancy["metadata"]["keywords"] = None

    def _format_time(self, seconds: float) -> str:
        """
        Format time in a human-readable format.

        Args:
            seconds (float): Time in seconds.

        Returns:
            str: Formatted time string.
        """
        if seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.1f}m"
        else:
            hours = seconds / 3600
            return f"{hours:.1f}h"

    def _update_vacancy_data(self, idx: int, result: VacancyData) -> None:
        """
        Update vacancy data with extracted information.

        Args:
            idx (int): Index of the vacancy in the data list.
            result (VacancyData): Extracted data to update.
        """
        result_dict = result.model_dump()

        # Update hard_skills, soft_skills, optional, and tools in requirements
        if "requirements" not in self.data[idx]:
            self.data[idx]["requirements"] = {}

        self.data[idx]["requirements"]["hard_skills"] = result_dict.get("hard_skills")
        self.data[idx]["requirements"]["soft_skills"] = result_dict.get("soft_skills")
        self.data[idx]["requirements"]["optional"] = result_dict.get("optional")
        self.data[idx]["requirements"]["tools"] = result_dict.get("tools")

        # Update grade and functions in job_info
        if "job_info" not in self.data[idx]:
            self.data[idx]["job_info"] = {}

        self.data[idx]["job_info"]["grade"] = result_dict.get("grade")
        self.data[idx]["job_info"]["functions"] = result_dict.get("functions")

        # Update org_description and working_benefits in employer_info
        if "employer_info" not in self.data[idx]:
            self.data[idx]["employer_info"] = {}

        self.data[idx]["employer_info"]["org_description"] = result_dict.get("org_description")
        self.data[idx]["employer_info"]["working_benefits"] = result_dict.get("working_benefits")

        # Update keywords in metadata
        if "metadata" not in self.data[idx]:
            self.data[idx]["metadata"] = {}

        self.data[idx]["metadata"]["keywords"] = result_dict.get("keywords")

    async def process(self) -> None:  # noqa: C901
        """
        Execute the main processing loop.

        This method processes job vacancies in batches, saving progress
        after each batch and handling errors gracefully.
        """
        checkpoint = await self._load_checkpoint()
        processed_indices = set(checkpoint.get("processed_indices", []))
        failed_indices = set(checkpoint.get("failed_indices", []))

        all_indices = set(range(len(self.data)))
        remaining_indices = sorted(all_indices - processed_indices - failed_indices)

        total_batches = (len(remaining_indices) + self.batch_size - 1) // self.batch_size
        total_items = len(remaining_indices)

        # Remove checkpoint file if all vacancies were processed successfully
        if total_items == 0:
            await self.logger.info("All items have already been processed")

            # Remove checkpoint file if all vacancies were processed successfully
            if len(failed_indices) == 0 and self.checkpoint_path.exists():
                self.checkpoint_path.unlink()
                await self.logger.info(
                    "Checkpoint file removed as all vacancies were processed successfully"
                )
            return

        await self.logger.info(
            f"Starting processing of {total_items} items in {total_batches} batches"
        )
        await self.logger.info(f"Previously failed items: {len(failed_indices)}")

        # Create progress bar
        pbar = tqdm(
            total=total_batches,
            desc="Processing batches",
            unit="batch",
            bar_format=(
                "{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}{postfix}]"
            ),
        )

        batch_count = 0

        for batch_num in range(total_batches):
            start_time = time.time()
            start_idx = batch_num * self.batch_size
            batch_indices = remaining_indices[start_idx : start_idx + self.batch_size]

            if not batch_indices:
                break

            # Extract requirements for batch processing
            batch_descriptions = []
            valid_indices = []

            for idx in batch_indices:
                descriptions = self.data[idx].get("job_info", {}).get("description", "")

                if descriptions:
                    batch_descriptions.append(descriptions)
                    valid_indices.append(idx)
                else:
                    await self.logger.warning(f"No requirements found for vacancy at index {idx}")

            # Process batch if we have valid requirements
            if batch_descriptions:
                results = await self.processor.process_batch(batch_descriptions)

                # Update data with processed results
                for idx, result in zip(valid_indices, results, strict=False):
                    if result is not None:  # Successful processing
                        self._update_vacancy_data(idx, result)
                        processed_indices.add(idx)
                    else:
                        # Add to pending for later retry
                        failed_indices.add(idx)
            else:
                # All items in batch had no requirements
                failed_indices.update(batch_indices)

            # Update checkpoint and save results periodically
            batch_count += 1
            if batch_count % self.save_interval == 0:
                checkpoint = {
                    "processed_indices": list(processed_indices),
                    "failed_indices": list(failed_indices),
                }
                await self._save_checkpoint(checkpoint)
                await self._save_data()

            await self.logger.info(f"Completed batch {batch_num + 1}/{total_batches}")

            # Calculate and record batch processing time
            batch_time = time.time() - start_time
            self.batch_times.append(batch_time)

            # Calculate statistics for progress bar
            avg_time = sum(self.batch_times) / len(self.batch_times) if self.batch_times else 0
            items_processed = len(processed_indices)
            items_per_second = self.batch_size / avg_time if avg_time > 0 else 0

            # Update progress bar
            pbar.set_postfix(
                {
                    "avg_time": self._format_time(avg_time),
                    "processed": f"{items_processed}/{len(self.data)}",
                    "failed": f"{len(failed_indices)}",
                    "items/s": f"{items_per_second:.1f}",
                }
            )
            pbar.update(1)

        pbar.close()

        # Final save
        checkpoint = {
            "processed_indices": list(processed_indices),
            "failed_indices": list(failed_indices),
        }
        await self._save_checkpoint(checkpoint)
        await self._save_data()

        # Print final statistics
        if self.batch_times:
            total_time = sum(self.batch_times)
            avg_batch_time = total_time / len(self.batch_times)
            await self.logger.info(
                f"Processing completed in {self._format_time(total_time)}\n"
                f"Average batch processing time: {self._format_time(avg_batch_time)}\n"
                f"Successfully processed: {len(processed_indices)} items\n"
                f"Failed to process: {len(failed_indices)} items"
            )

            # Remove checkpoint file if all vacancies were processed successfully
            if (
                len(failed_indices) == 0
                and len(processed_indices) == len(self.data)
                and self.checkpoint_path.exists()
            ):
                self.checkpoint_path.unlink()
                await self.logger.info(
                    "Checkpoint file removed as all vacancies were processed successfully"
                )


async def main():
    """
    Main entry point for the application.

    Configures and runs the data processing pipeline.
    """
    # Set up logger
    logger = await setup_logger(__name__)

    config: dict[str, Any] = dict(
        input_path=Path("./data/raw_vacancies.json"),
        output_path=Path("./data/processed_vacancies.json"),
        checkpoint_path=Path("./data/checkpoint.json"),
        batch_size=10,
        save_interval=10,
        logger=logger,
        # Kwargs for VacancyProcessor
    )

    # Retry mechanism for the entire process
    max_global_retries = 3
    for attempt in range(max_global_retries):
        try:
            processor = JSONDataProcessor(**config)
            await processor.process()
            await logger.info("Processing completed successfully")
            break
        except Exception as e:
            await logger.error(f"Global attempt {attempt + 1} failed: {e}")
            if attempt < max_global_retries - 1:
                pass
            else:
                logger.error("All global retry attempts failed")
                raise

    # Shut down the logger
    await logger.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
