"""tools/preprocess.py 단위 테스트."""
import sys
from pathlib import Path

# tools/ 디렉토리를 import path에 추가
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "tools"))

from preprocess import doc_to_docstring, preprocess_kmd


class TestDocToDocstring:
    def test_empty(self):
        assert doc_to_docstring("") == ""
        assert doc_to_docstring("   ") == ""

    def test_plain_text(self):
        assert doc_to_docstring("Hello world") == "Hello world"

    def test_code_tag(self):
        assert "``MediaObject``" in doc_to_docstring("<code>MediaObject</code>")

    def test_bold_tag(self):
        assert "**bold**" in doc_to_docstring("<b>bold</b>")

    def test_strong_tag(self):
        assert "**strong**" in doc_to_docstring("<strong>strong</strong>")

    def test_italic_tag(self):
        assert "*italic*" in doc_to_docstring("<i>italic</i>")

    def test_em_tag(self):
        assert "*emphasis*" in doc_to_docstring("<em>emphasis</em>")

    def test_heading_h2(self):
        result = doc_to_docstring("<h2>Properties</h2>")
        assert "Properties" in result
        assert "~" in result

    def test_list_items(self):
        result = doc_to_docstring("<ul><li>item1</li><li>item2</li></ul>")
        assert "item1" in result
        assert "item2" in result

    def test_anchor_tag(self):
        result = doc_to_docstring("<a href='https://example.com'>Link Text</a>")
        assert "`Link Text <https://example.com>`_" in result

    def test_rom_cls(self):
        assert ":class:`MediaPipeline`" in doc_to_docstring(":rom:cls:`MediaPipeline`")

    def test_rom_cls_with_display(self):
        result = doc_to_docstring(":rom:cls:`endpoints <Endpoint>`")
        assert ":class:`endpoints `" in result or ":class:`endpoints`" in result

    def test_rom_attr(self):
        assert ":attr:`getMediaState`" in doc_to_docstring(":rom:attr:`getMediaState`")

    def test_rom_evt(self):
        assert ":class:`Error`" in doc_to_docstring(":rom:evt:`Error`")

    def test_rom_enum(self):
        assert ":class:`MediaType`" in doc_to_docstring(":rom:enum:`MediaType`")

    def test_html_entity(self):
        assert "<" in doc_to_docstring("&lt;")
        assert ">" in doc_to_docstring("&gt;")

    def test_br_tag(self):
        result = doc_to_docstring("line1<br/>line2")
        assert "line1" in result
        assert "line2" in result

    def test_p_tag(self):
        result = doc_to_docstring("<p>paragraph</p>")
        assert "paragraph" in result

    def test_remaining_tags_removed(self):
        result = doc_to_docstring("<blockquote><dl><dt>term</dt><dd>def</dd></dl></blockquote>")
        assert "<" not in result or "`" in result  # RST links may contain <

    def test_consecutive_blank_lines(self):
        result = doc_to_docstring("a\n\n\n\n\nb")
        assert "\n\n\n" not in result

    def test_multiline_code(self):
        """<code> 안에 줄바꿈이 있으면 공백으로 치환."""
        result = doc_to_docstring("<code>some\n  long\n  code</code>")
        assert "``some long code``" in result
        assert "\n" not in result.split("``")[1] if "``" in result else True

    def test_multiline_strong(self):
        """<strong> 안에 줄바꿈이 있으면 한 줄로 합쳐야 함."""
        result = doc_to_docstring("<strong>\n  Note that the default\n  value\n</strong>")
        assert "**" in result
        assert result.count("**") == 2  # 열고 닫기
        # ** 사이에 줄바꿈이 없어야 함
        bold_content = result.split("**")[1]
        assert "\n" not in bold_content

    def test_dl_dt_dd(self):
        """<dl>/<dt>/<dd> → 정의 리스트."""
        result = doc_to_docstring("<dl><dt>Term</dt><dd>Definition</dd></dl>")
        assert "Term" in result
        assert "Definition" in result

    def test_nested_list(self):
        result = doc_to_docstring("<ul><li>outer<ul><li>inner</li></ul></li></ul>")
        assert "outer" in result
        assert "inner" in result


class TestPreprocessKmd:
    def test_preserves_structure(self):
        kmd = {
            "name": "test",
            "version": "1.0",
            "remoteClasses": [
                {"name": "Foo", "doc": "<b>bold</b>"}
            ],
        }
        result = preprocess_kmd(kmd)
        assert result["name"] == "test"
        assert result["remoteClasses"][0]["name"] == "Foo"
        assert "**bold**" in result["remoteClasses"][0]["doc"]

    def test_does_not_modify_original(self):
        kmd = {"doc": "<code>X</code>"}
        preprocess_kmd(kmd)
        assert kmd["doc"] == "<code>X</code>"

    def test_nested_doc_fields(self):
        kmd = {
            "remoteClasses": [{
                "name": "A",
                "doc": ":rom:cls:`B`",
                "methods": [{
                    "name": "m",
                    "doc": "<i>hello</i>",
                    "params": [{"name": "p", "doc": "<b>param</b>"}],
                }],
            }],
        }
        result = preprocess_kmd(kmd)
        assert ":class:`B`" in result["remoteClasses"][0]["doc"]
        assert "*hello*" in result["remoteClasses"][0]["methods"][0]["doc"]
        assert "**param**" in result["remoteClasses"][0]["methods"][0]["params"][0]["doc"]
