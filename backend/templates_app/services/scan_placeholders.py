import re

from pptx import Presentation

# Placeholders are typed directly into PowerPoint as literal tokens, e.g.
# [[ITEM_1_NAME]]. This fixed syntax (vs. trying to infer intent from
# arbitrary text) is what makes reliable scanning/merging possible with
# python-pptx.
TOKEN_PATTERN = re.compile(r"\[\[[A-Z0-9_]+\]\]")


def scan_placeholders(pptx_path_or_file):
    """Return the sorted list of distinct [[TOKEN]] placeholders found
    anywhere in the given .pptx file's text runs."""
    presentation = Presentation(pptx_path_or_file)
    tokens = set()

    for slide in presentation.slides:
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    tokens.update(TOKEN_PATTERN.findall(run.text))

    return sorted(tokens)
