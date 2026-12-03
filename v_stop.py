"""v_stop: Run (Instant) repeats a workflow until ImpactConditionalStopIteration ends it."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rec import Rec

with Rec(sys.argv[1], HERE / "video", "conditional-stop-iteration") as r:
    page = r.page
    state = lambda step: r.note(f"{step}: number widget {r.value(2, 'value')}, last prompt showed {r.text(5)!r}, mode {page.evaluate('() => window.app.extensionManager.queueSettings.mode')}")
    r.load("<tutorials>/ComfyUI-Impact-Pack/workflow/conditional-stop-iteration.png")
    r.start()
    state("start")
    r.say("The Int counts the prompts: increment gives each prompt the next number. Stop at is 3", 2600)
    r.say("Select Run (Instant) in the menu next to the Run button")
    r.over(page.get_by_test_id("queue-mode-menu-trigger"), 500); r.click(900)
    r.over(page.get_by_role("menuitemradio", name="Run (Instant)", exact=True), 700); r.click(700)
    page.keyboard.press("Escape"); page.wait_for_timeout(700)
    r.say("Click Run once. The workflow repeats on its own: 0, 1, 2, 3", 600)
    r.run(1500, times=4)
    r.say("At 3 the comparison is true, and Conditional Stop Iteration ends the repetition", 3200)
    state("after the repetition")
    r.over(page.get_by_test_id("queue-mode-menu-trigger"), 300); r.click(600)
    page.get_by_role("menuitemradio", name="Run", exact=True).click(); page.keyboard.press("Escape")
