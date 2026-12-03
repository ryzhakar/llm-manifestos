import pytest
from unharness.compile import compile_prompt, constitution_block, stack_view
from unharness.config import UnharnessError
from unharness.resolve import Document

DRY = Document("dry", "one home", "DRY TEXT", "a" * 64)
KISS = Document("kiss", None, "KISS TEXT\nsecond line", "b" * 64)
STACK = f"<stack>\ndry {'a' * 64} one home\nkiss {'b' * 64}\n</stack>"
INTERPLAY_BODY = "<interplay>\nThe elements agree.\n</interplay>"
COMMITMENTS_BODY = "<commitments>\nI must, and I will.\n</commitments>"
INTERPLAY = f"{STACK}\n\n{INTERPLAY_BODY}\n"
COMMITMENTS = f"{STACK}\n\n{COMMITMENTS_BODY}\n"
PREAMBLE_AND_CONSTITUTION = (
    "<harness>\nPREAMBLE\n</harness>\n\n"
    "<constitution>\n"
    '<dry governs="one home">\nDRY TEXT\n</dry>\n'
    "<kiss>\nKISS TEXT\nsecond line\n</kiss>\n"
    "</constitution>"
)


def test_the_prompt_is_the_preamble_the_constitution_and_the_two_session_files_without_their_stack_blocks():
    prompt = compile_prompt([DRY, KISS], "PREAMBLE", INTERPLAY, COMMITMENTS)

    assert prompt == f"{PREAMBLE_AND_CONSTITUTION}\n\n{INTERPLAY_BODY}\n\n{COMMITMENTS_BODY}"


def test_the_stack_view_is_the_stack_block_with_one_sha256_line_per_element_then_the_constitution():
    view = stack_view([DRY, KISS])

    assert view == STACK + "\n\n" + constitution_block([DRY, KISS])


def stopped_by(interplay, commitments, documents=(DRY, KISS)) -> str:
    with pytest.raises(UnharnessError) as failure:
        compile_prompt(list(documents), "PREAMBLE", interplay, commitments)
    return str(failure.value)


def test_an_absent_session_file_leaves_its_part_out_and_two_absent_ones_end_the_prompt_at_the_constitution():
    assert compile_prompt([DRY, KISS], "PREAMBLE", None, COMMITMENTS) == f"{PREAMBLE_AND_CONSTITUTION}\n\n{COMMITMENTS_BODY}"
    assert compile_prompt([DRY, KISS], "PREAMBLE", None, None) == PREAMBLE_AND_CONSTITUTION


def test_a_current_interplay_file_beside_an_absent_commitments_file_is_the_one_part_after_the_constitution():
    assert compile_prompt([DRY, KISS], "PREAMBLE", INTERPLAY, None) == f"{PREAMBLE_AND_CONSTITUTION}\n\n{INTERPLAY_BODY}"


def test_the_interplay_file_is_checked_first_an_absent_one_passes_and_the_first_faulty_one_stops_the_prompt():
    edited_dry = Document("dry", "one home", "EDITED", "c" * 64)
    no_block = "<interplay>\nx\n</interplay>\n"

    assert stopped_by(None, COMMITMENTS, [edited_dry, KISS]) == (
        ".manifestos/commitments.md is stale (changed: dry); run /compile-commitments"
    )
    assert stopped_by(no_block, COMMITMENTS, [edited_dry, KISS]) == (
        ".manifestos/interplay.md has no <stack> block; run /compile-commitments"
    )


def test_a_session_file_written_for_another_stack_names_each_changed_element():
    edited_dry = Document("dry", "one home", "EDITED", "c" * 64)
    added = Document("yagni", None, "YAGNI TEXT", "d" * 64)

    assert stopped_by(INTERPLAY, COMMITMENTS, [edited_dry, KISS]) == (
        ".manifestos/interplay.md is stale (changed: dry); run /compile-commitments"
    )
    assert stopped_by(INTERPLAY, COMMITMENTS, [DRY, KISS, added]) == (
        ".manifestos/interplay.md is stale (changed: yagni); run /compile-commitments"
    )
    assert stopped_by(INTERPLAY, COMMITMENTS, [DRY]) == (
        ".manifestos/interplay.md is stale (changed: kiss); run /compile-commitments"
    )


def test_a_session_file_written_for_the_same_elements_in_another_order_is_stale():
    assert stopped_by(INTERPLAY, COMMITMENTS, [KISS, DRY]) == (
        ".manifestos/interplay.md is stale (reordered); run /compile-commitments"
    )


def test_a_session_file_without_a_stack_block_is_stale():
    assert stopped_by("<interplay>\nx\n</interplay>\n", COMMITMENTS) == (
        ".manifestos/interplay.md has no <stack> block; run /compile-commitments"
    )


def test_a_double_quote_in_a_purpose_becomes_a_single_quote_in_governs():
    quoted = Document("dry", 'the "one home" rule', "DRY TEXT", "a" * 64)

    assert "<dry governs=\"the 'one home' rule\">" in constitution_block([quoted])
