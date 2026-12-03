import flet.testing as ftt


async def test_digit_buttons_update_display(flet_app: ftt.FletTestApp):
    tester = flet_app.tester

    await tester.pump_and_settle()

    assert (await tester.find_by_text("0")).count == 1

    await tester.tap(await tester.find_by_text("7"))
    await tester.pump_and_settle()
    await tester.tap(await tester.find_by_text("8"))
    await tester.pump_and_settle()

    assert (await tester.find_by_text("78")).count == 1
