import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import guarda_de_resultado as g


def test_first_reading_is_ok(tmp_path):
    st = str(tmp_path / "s.json")
    assert g.check(st, 5, 30, now=1000)[0] == "ok"


def test_rising_number_resets_clock(tmp_path):
    st = str(tmp_path / "s.json")
    g.check(st, 5, 30, now=0)
    assert g.check(st, 6, 30, now=3000)[0] == "ok"
    assert g.check(st, 6, 30, now=3000 + 29 * 60)[0] == "ok"


def test_same_number_after_limit_is_stalled(tmp_path):
    st = str(tmp_path / "s.json")
    g.check(st, 5, 30, now=0)
    status, msg = g.check(st, 5, 30, now=31 * 60)
    assert status == "stalled" and "stuck at 5" in msg


def test_lower_number_does_not_count_as_progress(tmp_path):
    st = str(tmp_path / "s.json")
    g.check(st, 5, 30, now=0)
    assert g.check(st, 3, 30, now=40 * 60)[0] == "stalled"


def test_touching_the_file_is_only_a_pulse(tmp_path):
    f, st = tmp_path / "done.txt", str(tmp_path / "s.json")
    f.write_text("7 done")
    g.check(st, g.read_counter(str(f)), 30, now=0)
    f.write_text("7 done")  # rewritten, fresh mtime, same result
    assert g.check(st, g.read_counter(str(f)), 30, now=45 * 60)[0] == "stalled"


def test_rate_is_measured(tmp_path):
    st = str(tmp_path / "s.json")
    g.check(st, 10, 30, now=0)
    assert "20.0 per hour" in g.check(st, 20, 30, now=1800)[1]


def test_unreadable_counter_exit_2(tmp_path):
    assert g.read_counter(str(tmp_path / "nope.txt")) is None
    assert g.main(["check", "--state", str(tmp_path / "s.json"), "--counter-file", str(tmp_path / "nope.txt")]) == 2


def test_cli_exit_1_and_on_stall_runs(tmp_path):
    f, st, mark = tmp_path / "d.txt", tmp_path / "s.json", tmp_path / "mark"
    f.write_text("4")
    code = "open(%r,'w').write('x')" % str(mark)
    args = ["check", "--state", str(st), "--counter-file", str(f), "--max-idle", "0",
            "--on-stall", '%s -c "%s"' % (sys.executable, code)]
    assert g.main(args) == 0
    assert g.main(args) == 1 and mark.exists()
