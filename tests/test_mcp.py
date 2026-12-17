import unittest

import main


class MCPRequestParsingTests(unittest.TestCase):
    def test_extracts_valid_mcp_request(self):
        raw = '{"321_mcp_call":{"server":"Roblox Studio","tool":"create_script","arguments":{"name":"ModuleScript"}}}'
        self.assertEqual(
            main.extract_mcp_request(raw),
            {
                "server": "Roblox Studio",
                "tool": "create_script",
                "arguments": {"name": "ModuleScript"},
            },
        )

    def test_extracts_json_after_leading_text(self):
        raw = 'Tool request:\n{"321_mcp_call":{"server":"GitHub","tool":"list_repos","arguments":{}}}'
        self.assertEqual(
            main.extract_mcp_request(raw),
            {"server": "GitHub", "tool": "list_repos", "arguments": {}},
        )

    def test_rejects_non_object_arguments(self):
        raw = '{"321_mcp_call":{"server":"GitHub","tool":"list_repos","arguments":[]}}'
        self.assertIsNone(main.extract_mcp_request(raw))

    def test_rejects_missing_server_or_tool(self):
        self.assertIsNone(main.extract_mcp_request('{"321_mcp_call":{"tool":"x","arguments":{}}}'))

    def test_ignores_normal_model_answer(self):
        self.assertIsNone(main.extract_mcp_request("MCP is a protocol for connecting tools."))


if __name__ == "__main__":
    unittest.main()
