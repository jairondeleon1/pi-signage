from pptx import Presentation


def resolve_path(data, dotted_path):
    """Resolve a dotted path like "items.0.name" against nested dicts/lists.
    Returns None if any segment is missing -- callers treat that as "leave
    this slot blank" rather than raising, since a fixed-slot template will
    routinely have more slots than the data has items.
    """
    value = data
    for part in dotted_path.split("."):
        if isinstance(value, list):
            try:
                value = value[int(part)]
            except (ValueError, IndexError):
                return None
        elif isinstance(value, dict):
            value = value.get(part)
        else:
            return None
        if value is None:
            return None
    return value


def merge_template(template, field_mapping, normalized_menu_data, output_path):
    """Fill a copy of `template`'s pptx with values from normalized_menu_data
    according to field_mapping (token -> dotted path) and save the result to
    output_path. The stored template file is never modified -- it's opened
    fresh on every call.

    Replacement happens at the *run* level (not paragraph.text) so each
    token's existing font/color/size survives the merge. A token whose path
    doesn't resolve (e.g. slot 6 of 8 with only 3 menu items back) is
    replaced with an empty string, so unused fixed slots quietly go blank
    instead of showing raw placeholder text.
    """
    template.pptx_file.open("rb")
    presentation = Presentation(template.pptx_file)
    template.pptx_file.close()

    resolved_values = {}
    for token, path in field_mapping.items():
        value = resolve_path(normalized_menu_data, path)
        resolved_values[token] = "" if value is None else str(value)

    for slide in presentation.slides:
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    for token, value in resolved_values.items():
                        if token in run.text:
                            run.text = run.text.replace(token, value)

    presentation.save(output_path)
    return output_path
