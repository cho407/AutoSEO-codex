"""Synthetic inputs only."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins" / "autoseo" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import blog_review as review  # noqa: E402


def post(*blocks, key="p1", **changes):
    return {"id": key, "title": "봄 정원", "terms": [], "blocks": list(blocks), **changes}


def packet(*posts):
    return {"schema_version": 1, "posts": list(posts)}


def test_offline_cli_separates_roles_and_keeps_text_private(tmp_path):
    data = packet(post(
        {"role": "blank"}, {"role": "image", "text": "정원"},
        {"role": "body", "text": "정원에서 봐요."},
        {"role": "heading", "text": "정원 ABC"},
        {"role": "body", "text": "정원 정원입니다."},
        {"role": "quote", "text": "정원"}, {"role": "table", "text": "정원"},
        {"role": "source", "text": "정원", "href": "https://example.org/private"},
        {"role": "divider"}, title="봄　 정원 Ａbc", terms=["정원", "봄 정원", "abc"],
    ))
    path = tmp_path / "review.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    run = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "blog_review.py"), str(path)],
        check=True, capture_output=True, text=True,
    )
    result = json.loads(run.stdout)
    output = json.dumps(result, ensure_ascii=False).lower()
    assert not run.stderr and all(s not in output for s in ("정원", "abc", "example.org", "score"))
    item, = result["posts"]
    assert item["id"] == "p1"
    assert item["terms"] == [
        {"index": 0, "title": 1, "opening": 1, "body": 3, "headings": 1},
        {"index": 1, "title": 1, "opening": 0, "body": 0, "headings": 0},
        {"index": 2, "title": 1, "opening": 0, "body": 0, "headings": 1},
    ]
    assert item["structure"]["image_only_lead"] == 1
    assert item["structure"]["heading_indices"] == [3]
    assert item["structure"]["paragraph_lengths"] == [len("정원에서 봐요."), len("정원 정원입니다.")]
    assert item["voice"] == {"yo": 1, "formal": 1}


def test_reuse_groups_require_distinct_posts_and_exact_role_matches():
    start = {"role": "body", "text": "봄  안내"}
    heading = {"role": "heading", "text": "순서"}
    end = {"role": "body", "text": "마침"}
    one = post(start, heading, heading, end, {"role": "image"})
    assert not review.review(packet(one))["repeats"]
    groups = review.review(packet(
        one, post(dict(start, text=" 봄 안내 "), heading, end, key="p2"),
        post(dict(start, text="봄 안내 추가"), key="p3"),
    ))["repeats"]
    assert {g["reason"]: g["matches"] for g in groups} == {
        "same-opening": {"p1": [0], "p2": [0]},
        "same-heading": {"p1": [1, 2], "p2": [1]},
        "same-ending": {"p1": [3], "p2": [2]},
    }
    assert "봄" not in json.dumps(groups, ensure_ascii=False)


def test_local_link_candidates_preserve_path_case_and_skip_text_only():
    url = "https://example.org/Guide-"
    item = review.review(packet(post(
        {"role": "source", "text": "출처: https://EXAMPLE.org/Guide-", "href": url},
        {"role": "body", "text": "다른 문단입니다."}, {"role": "divider"},
        {"role": "body", "text": "part-2.pdf"},
        {"role": "heading", "text": "다음 단계출처: 안내서"},
        {"role": "body", "text": url.lower(), "href": url},
        {"role": "source", "text": url},
        {"role": "heading", "text": "자료 출처"},
    )))["posts"][0]
    assert item["issues"] == [
        {"reason": "possible-split-url", "block": 0, "suffix_block": 3},
        {"reason": "glued-source-label", "block": 4},
        {"reason": "visible-url-mismatch", "block": 5},
        {"reason": "visible-url-no-target", "block": 6},
    ]
    assert "example.org" not in json.dumps(item)


def test_source_candidates_ignore_normal_labels_and_prefer_visible_suffix():
    base = "https://example.org/"
    item = review.review(packet(post(
        {"role": "heading", "text": "Resources"},
        {"role": "source", "text": "자료출처: " + base + "Source", "href": base + "Source"},
        {"role": "source", "text": base + "Page_(A)", "href": base + "Page_(A)"},
        {"role": "source", "text": base + "a-파일.pdf", "href": base + "a-"},
        {"role": "body", "text": "Introduction"},
        {"role": "body", "text": "설명을 읽어 보세요."},
        {"role": "body", "text": "파일.pdf"},
    )))["posts"][0]
    assert item["issues"] == [
        {"reason": "visible-url-mismatch", "block": 3},
        {"reason": "possible-split-url", "block": 3, "suffix_block": 6},
    ]


def test_reference_labels_require_a_join_and_colon():
    labels = [
        "붙인 제목참고 자료: 기관", "제목참고자료: 기관", "선택 방법참고 자료: 기관",
        "안내참고자료: 문서", "순서참고 자료： 원문",
        "붙인 제목 참고 자료: 기관", "제목 참고자료: 기관", "학습참고자료",
        "참고 자료: 기관", "참고자료: 기관",
    ]
    item = review.review(packet(post(*({"role": "heading", "text": s} for s in labels))))["posts"][0]
    assert item["issues"] == [{"reason": "glued-source-label", "block": i} for i in range(5)]


def test_unicode_paths_and_truncated_encoded_target():
    base = "https://example.org/"
    encoded = base + "%ED%95%9C%EA%B8%80"
    item = review.review(packet(post(
        {"role": "source", "text": base + "한글", "href": encoded},
        {"role": "body", "text": "(" + base + "한글)", "href": encoded.lower()},
        {"role": "source", "text": base + "한글/A", "href": encoded + "/a"},
        {"role": "source", "text": base + "한글?q=A", "href": encoded + "?q=a"},
        {"role": "source", "text": base + "한글/A", "href": encoded + "%2FA"},
        {"role": "source", "text": base + "한글-파일.pdf", "href": encoded + "-"},
        {"role": "body", "text": "Introduction"},
        {"role": "body", "text": "파일.pdf"},
    )))["posts"][0]
    assert item["issues"] == [
        *({"reason": "visible-url-mismatch", "block": i} for i in range(2, 6)),
        {"reason": "possible-split-url", "block": 5, "suffix_block": 7},
    ]


def test_visible_url_without_target_requires_a_full_url():
    item = review.review(packet(post(
        {"role": "source", "text": "출처: https://example.org/한글"},
        {"role": "heading", "text": "(http://example.org)", "href": ""},
        {"role": "body", "text": "보기 https://example.org/path"},
        {"role": "source", "text": "참고 자료: 기관"},
        {"role": "source", "text": "https:///path"},
        {"role": "quote", "text": "https://example.org/"},
    )))["posts"][0]
    assert item["issues"] == [{"reason": "visible-url-no-target", "block": i} for i in range(3)]
    assert "example.org" not in json.dumps(item)


def test_glued_heading_prefix_groups_only_distinct_suffixes_across_posts():
    def heading(text):
        return {"role": "heading", "text": text}

    same = heading("안내참고자료: 문서")
    groups = review.review(packet(
        post(heading("선택 방법참고 자료: 기관"), same, heading("목록출처: 갑"), heading("목록출처: 을")),
        post(heading("선택 방법출처: 문서"), same, key="p2"),
        post(heading("선택 방법 참고 자료: 기관"), heading("선택 방법들참고자료: 기관"), key="p3"),
    ))["repeats"]
    assert groups == [
        {"reason": "same-heading", "matches": {"p1": [1], "p2": [1]}},
        {"reason": "same-heading-prefix", "matches": {"p1": [0], "p2": [0]}},
    ]


def test_per_post_candidate_cap_and_maximum_shape():
    blocks = [{"role": "heading", "text": "목록출처: 원문"}] * 500
    item = review.review(packet(post(*blocks)))["posts"][0]
    assert len(item["issues"]) == review.MAX_ISSUES
    assert item["omitted_issues"] == 500 - review.MAX_ISSUES
    labels = [{"role": "heading", "text": str(i)} for i in range(500)]
    groups = review.review(packet(post(*labels), post(*labels, key="p2")))
    assert len(groups["repeats"]) == review.MAX_REPEATS
    assert groups["omitted_repeats"] == 500 - review.MAX_REPEATS
    data = packet(*(post(*([{"role": "image"}] * 500), key=str(i)) for i in range(40)))
    assert len(review.review(data)["posts"]) == 40


def test_invalid_inputs_fail_closed(tmp_path, capsys):
    valid = post({"role": "body", "text": "private"})
    path = tmp_path / "private.json"
    for bad in (
        None, packet(), packet(*[dict(valid, id=str(i)) for i in range(41)]),
        dict(packet(valid), schema_version=True), dict(packet(valid), unknown=0),
        packet(valid, valid), packet(dict(valid, id="private@example.org")),
        packet(dict(valid, title=1)), packet(dict(valid, extra=True)),
        packet(dict(valid, terms="abc")), packet(dict(valid, terms=[" "])),
        packet(dict(valid, terms=["a"] * 100)), packet(dict(valid, blocks=valid["blocks"] * 501)),
        packet(dict(valid, terms=[False])), packet(dict(valid, title="x" * 501)),
        packet(post({"role": "source", "text": "x", "href": "x" * 2049})),
        packet(post({"role": "body", "text": "x" * 8193})),
        packet(post({"role": "heading"})), packet(post({"role": []})),
        packet(post({"role": "caption"})), packet(post({"role": "image", "text": False})),
        packet(post({"role": "blank", "href": None})), packet(post({"role": "table", "x": 1})),
    ):
        with pytest.raises(ValueError):
            review.review(bad)
    raw = json.dumps(packet(valid)).encode()
    for payload in (
        b"{", raw.replace(b"private", b"\xff"), raw.replace(b"private", b"\\ud800"),
        raw.replace(b'"role":', b'"role":"image","role":'), b" " * review.MAX_BYTES + raw,
    ):
        path.write_bytes(payload)
        with pytest.raises(SystemExit) as error:
            review.main([str(path)])
        captured = capsys.readouterr()
        assert error.value.code == 2 and not captured.out and "private" not in captured.err
    path.write_bytes(raw)
    other = tmp_path / "private.txt"
    other.write_bytes(raw)
    directory = tmp_path / "folder.json"
    directory.mkdir()
    for args in ([], [str(path), "--private"], [str(other)], [str(directory)]):
        with pytest.raises(SystemExit):
            review.main(args)
        captured = capsys.readouterr()
        assert not captured.out and "private" not in captured.err
