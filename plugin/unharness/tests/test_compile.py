import pytest
from unharness.compile import FULL_FILES, compile_prompt, constitution_block, stack_block, stack_view, stop_at_fault
from unharness.config import UnharnessError
from unharness.resolve import Document

DRY = Document("dry", "one home", "DRY TEXT", "a" * 64)
KISS = Document("kiss", None, "KISS TEXT\nsecond line", "b" * 64)
STACK = f"<stack>\ndry {'a' * 64} one home\nkiss {'b' * 64}\n</stack>"
INTERPLAY = f"{STACK}\n\n<interplay>\nThe elements agree.\n</interplay>\n"
COMMITMENTS = f"{STACK}\n\n<commitments>\nI must, and I will.\n</commitments>\n"


def test_the_prompt_is_the_preamble_the_constitution_and_the_two_session_files_without_their_stack_blocks():
    prompt = compile_prompt([DRY, KISS], "PREAMBLE", INTERPLAY, COMMITMENTS, [DRY, KISS], FULL_FILES, [], stop_at_fault)

    assert prompt == (
        "<harness>\nPREAMBLE\n</harness>\n\n"
        "<constitution>\n"
        '<dry governs="one home">\nDRY TEXT\n</dry>\n'
        "<kiss>\nKISS TEXT\nsecond line\n</kiss>\n"
        "</constitution>\n\n"
        "<interplay>\nThe elements agree.\n</interplay>\n\n"
        "<commitments>\nI must, and I will.\n</commitments>"
    )


def test_the_stack_view_is_the_stack_block_with_one_sha256_line_per_element_then_the_constitution():
    view = stack_view([DRY, KISS])

    assert view == STACK + "\n\n" + constitution_block([DRY, KISS])


def stopped_by(interplay, commitments, documents=(DRY, KISS)) -> str:
    with pytest.raises(UnharnessError) as failure:
        compile_prompt(list(documents), "PREAMBLE", interplay, commitments, documents, FULL_FILES, [], stop_at_fault)
    return str(failure.value)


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


def test_a_session_file_names_the_element_whose_repeat_left_the_stack_or_joined_it():
    recorded_twice = f"{stack_block([DRY, DRY, KISS])}\n\nAgree.\n"

    assert stopped_by(recorded_twice, COMMITMENTS, [DRY, KISS]) == (
        ".manifestos/interplay.md is stale (changed: dry); run /compile-commitments"
    )
    assert stopped_by(INTERPLAY, COMMITMENTS, [DRY, DRY, KISS]) == (
        ".manifestos/interplay.md is stale (changed: dry); run /compile-commitments"
    )


def test_a_session_file_without_a_stack_block_is_stale():
    assert stopped_by("<interplay>\nx\n</interplay>\n", COMMITMENTS) == (
        ".manifestos/interplay.md has no <stack> block; run /compile-commitments"
    )


def test_a_double_quote_in_a_purpose_becomes_a_single_quote_in_governs():
    quoted = Document("dry", 'the "one home" rule', "DRY TEXT", "a" * 64)

    assert "<dry governs=\"the 'one home' rule\">" in constitution_block([quoted])
