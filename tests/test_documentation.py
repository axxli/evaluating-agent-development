import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")


class DocumentationLanguageTests(unittest.TestCase):
    def test_skill_documentation_is_english_except_bilingual_readme(self):
        documents = [ROOT / "SKILL.md", ROOT / "agents" / "openai.yaml"]
        documents.extend(sorted((ROOT / "references").glob("*.md")))
        documents.extend(sorted((ROOT / "assets").glob("*.json")))
        failures = []
        for path in documents:
            matches = sorted(set(HAN.findall(path.read_text())))
            if matches:
                failures.append(f"{path.relative_to(ROOT)} contains Han characters: {''.join(matches)}")
        self.assertEqual(failures, [], "\n".join(failures))

    def test_readme_has_complete_english_and_simplified_chinese_sections(self):
        readme = ROOT / "README.md"
        self.assertTrue(readme.is_file(), "README.md is required")
        text = readme.read_text()
        self.assertIn("## English", text)
        self.assertIn("## 简体中文", text)
        self.assertGreater(sum(character.isascii() and character.isalpha() for character in text), 500)
        self.assertGreater(len(HAN.findall(text)), 100)
        for heading in ("Purpose", "Installation", "Quick start", "Outputs", "Platform support", "Evidence boundaries"):
            self.assertIn(f"### {heading}", text)
        for heading in ("用途", "安装", "快速开始", "输出", "平台支持", "证据边界"):
            self.assertIn(f"### {heading}", text)


if __name__ == "__main__":
    unittest.main()
