"""The delegated Live backend fills every optional parameter; blanks must not reach MCP."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "addons/pipecat_assist"))

from types import SimpleNamespace
from app.mcp_bridge import _tool_arguments
from app.openai_live_ha import strict_nullable


class DropEmptyArgumentsTests(unittest.TestCase):
    def test_only_absent_delegate_fields_are_omitted(self):
        args = dict(query="", limit=0, exact=False, fields=[], required=None, optional=None)
        params = SimpleNamespace(arguments=args)
        tool = SimpleNamespace(required=["required"])
        self.assertEqual(_tool_arguments(params, object(), tool), args)
        self.assertEqual(
            _tool_arguments(params, SimpleNamespace(omit_optional_nulls=True), tool),
            {key: value for key, value in args.items() if key != "optional"},
        )

    def test_nullable_becomes_null_type_so_strict_models_can_omit(self):
        schema = {
            "type": "object",
            "properties": {
                "query": {"type": "string", "nullable": True},
                "search_types": {"anyOf": [{"type": "string"}, {"type": "array"}], "nullable": True},
                "nullable": {"type": "boolean"},
            },
        }
        self.assertEqual(
            strict_nullable(schema)["properties"],
            {
                "query": {"type": ["string", "null"]},
                "search_types": {"anyOf": [{"type": "string"}, {"type": "array"}, {"type": "null"}]},
                "nullable": {"type": "boolean"},
            },
        )


if __name__ == "__main__":
    unittest.main()
