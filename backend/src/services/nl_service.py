"""Natural language to SQL service using OpenAI-compatible APIs."""

import re
from dataclasses import dataclass

from openai import OpenAI

from src.config import config
from src.models.metadata import DatabaseMetadata
from src.models.query import ExportFormat
from src.utils.exceptions import LlmError
from src.utils.sql_parser import validate_sql


@dataclass
class NLQueryIntent:
    """Parsed natural language query intent."""

    sql: str
    export_requested: bool = False
    export_format: ExportFormat | None = None


class NLService:
    """Service for natural language to SQL conversion.

    Supports multiple LLM providers:
    - OpenAI (default)
    - DeepSeek (OpenAI-compatible API)
    """

    def __init__(self) -> None:
        self.client = None
        self.model = ""
        self._init_client()

    def _init_client(self) -> None:
        """Initialize the LLM client based on provider configuration."""
        provider = config.LLM_PROVIDER.lower()

        if provider == "deepseek":
            if not config.DEEPSEEK_API_KEY:
                return
            self.client = OpenAI(
                api_key=config.DEEPSEEK_API_KEY,
                base_url=config.DEEPSEEK_BASE_URL,
            )
            self.model = config.DEEPSEEK_MODEL
        else:  # openai (default)
            if not config.OPENAI_API_KEY:
                return
            self.client = OpenAI(
                api_key=config.OPENAI_API_KEY,
                base_url=config.OPENAI_BASE_URL,
            )
            self.model = config.OPENAI_MODEL

    def generate_sql(
        self, prompt: str, metadata: DatabaseMetadata | None
    ) -> str:
        """Generate SQL from natural language using LLM.

        Args:
            prompt: Natural language question
            metadata: Database metadata for context

        Returns:
            Generated SQL query

        Raises:
            LlmError: If generation fails
        """
        if not self.client:
            provider = config.LLM_PROVIDER.lower()
            raise LlmError(f"LLM API key not configured (provider: {provider})")

        if not prompt or not prompt.strip():
            raise LlmError("Prompt is required")

        metadata_text = self._format_metadata(metadata) if metadata else "No metadata available"

        system_prompt = f"""你是一个 SQL 专家。给定以下数据库结构：

{metadata_text}

请根据用户的自然语言问题生成对应的 PostgreSQL SELECT 查询。
只返回 SQL 语句，不要包含解释、markdown 格式或其他文本。
生成的 SQL 必须是有效的 PostgreSQL 语法。"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.1,
                timeout=config.LLM_TIMEOUT,
            )

            sql = response.choices[0].message.content
            if not sql:
                raise LlmError("LLM returned empty response")

            sql = sql.strip()
            if sql.startswith("```"):
                lines = sql.split("\n")
                sql = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])
                sql = sql.strip()

            validate_sql(sql)

            return sql

        except LlmError:
            raise
        except Exception as e:
            raise LlmError(f"Failed to generate SQL: {str(e)}") from e

    def _format_metadata(self, metadata: DatabaseMetadata) -> str:
        """Format metadata for LLM context."""
        lines = []

        for table in metadata.tables:
            columns_str = ", ".join(
                f"{col.name} ({col.data_type})" for col in table.columns
            )
            lines.append(f"Table {table.schema}.{table.name}: {columns_str}")

        for view in metadata.views:
            columns_str = ", ".join(
                f"{col.name} ({col.data_type})" for col in view.columns
            )
            lines.append(f"View {view.schema}.{view.name}: {columns_str}")

        return "\n".join(lines)

    def parse_export_intent(self, prompt: str) -> tuple[str, bool, ExportFormat | None]:
        """Parse export intent from natural language prompt.

        Detects if user wants to export results and in what format.

        Args:
            prompt: Natural language query

        Returns:
            Tuple of (cleaned_prompt, export_requested, export_format)
        """
        export_requested = False
        export_format: ExportFormat | None = None
        cleaned_prompt = prompt

        # Export keywords in Chinese and English
        export_patterns = [
            (r"导出[为成到]?\s*csv", ExportFormat.CSV),
            (r"导出[为成到]?\s*json", ExportFormat.JSON),
            (r"保存[为成到]?\s*csv", ExportFormat.CSV),
            (r"保存[为成到]?\s*json", ExportFormat.JSON),
            (r"输出[为成到]?\s*csv", ExportFormat.CSV),
            (r"输出[为成到]?\s*json", ExportFormat.JSON),
            (r"export\s*(to|as)?\s*csv", ExportFormat.CSV),
            (r"export\s*(to|as)?\s*json", ExportFormat.JSON),
            (r"save\s*(to|as)?\s*csv", ExportFormat.CSV),
            (r"save\s*(to|as)?\s*json", ExportFormat.JSON),
            (r"并导出", ExportFormat.CSV),  # Default to CSV
            (r"然后导出", ExportFormat.CSV),
            (r"and\s+export", ExportFormat.CSV),
        ]

        for pattern, fmt in export_patterns:
            if re.search(pattern, prompt, re.IGNORECASE):
                export_requested = True
                export_format = fmt
                # Remove export-related text from prompt
                cleaned_prompt = re.sub(pattern, "", prompt, flags=re.IGNORECASE)
                break

        # Clean up the prompt
        cleaned_prompt = re.sub(r"\s+", " ", cleaned_prompt).strip()
        # Remove trailing punctuation that might be left
        cleaned_prompt = re.sub(r"[，,。.]+$", "", cleaned_prompt).strip()

        return cleaned_prompt, export_requested, export_format

    def generate_sql_with_intent(
        self, prompt: str, metadata: DatabaseMetadata | None
    ) -> NLQueryIntent:
        """Generate SQL and parse export intent from natural language.

        Args:
            prompt: Natural language question (may include export request)
            metadata: Database metadata for context

        Returns:
            NLQueryIntent with SQL and export information
        """
        # Parse export intent first
        cleaned_prompt, export_requested, export_format = self.parse_export_intent(
            prompt
        )

        # Generate SQL using cleaned prompt
        sql = self.generate_sql(cleaned_prompt, metadata)

        return NLQueryIntent(
            sql=sql, export_requested=export_requested, export_format=export_format
        )
