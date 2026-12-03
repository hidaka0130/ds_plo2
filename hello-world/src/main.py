from dataclasses import field
import math

import flet as ft

ATM_IN_PA = 101325.0
MMHG_IN_PA = ATM_IN_PA / 760.0
CAL_IN_JOULE = 4.184
KELVIN_OFFSET = 273.15

UNIT_CATEGORIES = {
    "圧力": ["atm", "Pa", "mmHg"],
    "エネルギー": ["cal", "J"],
    "温度": ["℃", "K"],
}


def convert_unit(value: float, category: str, from_unit: str, to_unit: str) -> float:
    if from_unit == to_unit:
        return value

    if category == "圧力":
        to_pa = {
            "atm": value * ATM_IN_PA,
            "Pa": value,
            "mmHg": value * MMHG_IN_PA,
        }
        pa = to_pa[from_unit]
        from_pa = {
            "atm": pa / ATM_IN_PA,
            "Pa": pa,
            "mmHg": pa / MMHG_IN_PA,
        }
        return from_pa[to_unit]

    if category == "エネルギー":
        if from_unit == "cal" and to_unit == "J":
            return value * CAL_IN_JOULE
        if from_unit == "J" and to_unit == "cal":
            return value / CAL_IN_JOULE

    if category == "温度":
        if from_unit == "℃" and to_unit == "K":
            return value + KELVIN_OFFSET
        if from_unit == "K" and to_unit == "℃":
            return value - KELVIN_OFFSET

    raise ValueError(f"未対応の変換です: {category} ({from_unit} -> {to_unit})")


def apply_scientific_func(func_name: str, x: float) -> float:
    if func_name == "sin":
        val = math.sin(math.radians(x))
        return 0.0 if abs(val) < 1e-12 else val
    if func_name == "cos":
        val = math.cos(math.radians(x))
        return 0.0 if abs(val) < 1e-12 else val
    if func_name == "tan":
        if abs((x - 90.0) % 180.0) < 1e-9:
            raise ValueError("tan(90°) is undefined")
        val = math.tan(math.radians(x))
        if abs(val) > 1e12:
            raise ValueError("tan overflow")
        return 0.0 if abs(val) < 1e-12 else val
    if func_name == "x²":
        return x * x
    if func_name == "√x":
        if x < 0:
            raise ValueError("sqrt of negative")
        return math.sqrt(x)
    if func_name == "log":
        if x <= 0:
            raise ValueError("log domain error")
        return math.log10(x)
    if func_name == "ln":
        if x <= 0:
            raise ValueError("ln domain error")
        return math.log(x)
    raise ValueError(f"Unknown function: {func_name}")


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


@ft.control
class SciButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.TEAL_800
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 360
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20

        self.sub_info = ft.Text(
            value="モード: 通常 (deg)",
            color=ft.Colors.GREY_400,
            size=12,
        )
        # 計算式を表示するテキスト
        self.expression = ft.Text(
            value="",
            color=ft.Colors.GREY_400,
            size=15,
        )
        # 現在の入力値・計算結果を表示するテキスト
        self.result = ft.Text(
            value="0",
            color=ft.Colors.WHITE,
            size=28,
            weight=ft.FontWeight.BOLD,
        )

        # 関数パネル（三角関数・指数・対数：7ボタン）
        self.func_panel = ft.Container(
            visible=False,
            bgcolor=ft.Colors.GREY_900,
            border_radius=12,
            padding=8,
            content=ft.Column(
                spacing=6,
                controls=[
                    ft.Row(
                        controls=[
                            SciButton(content="sin", on_click=self.sci_button_clicked),
                            SciButton(content="cos", on_click=self.sci_button_clicked),
                            SciButton(content="tan", on_click=self.sci_button_clicked),
                            SciButton(content="x²", on_click=self.sci_button_clicked),
                        ]
                    ),
                    ft.Row(
                        controls=[
                            SciButton(content="√x", on_click=self.sci_button_clicked),
                            SciButton(content="log", on_click=self.sci_button_clicked),
                            SciButton(content="ln", on_click=self.sci_button_clicked),
                        ]
                    ),
                ],
            ),
        )

        # 単位換算用コントロール
        self.category_dropdown = ft.Dropdown(
            value="圧力",
            options=[ft.dropdown.Option(k) for k in UNIT_CATEGORIES.keys()],
            on_select=self.on_category_change,
            bgcolor=ft.Colors.GREY_900,
            color=ft.Colors.WHITE,
            border_color=ft.Colors.GREY_700,
            text_size=13,
            expand=True,
        )
        self.from_dropdown = ft.Dropdown(
            value="atm",
            options=[ft.dropdown.Option(u) for u in UNIT_CATEGORIES["圧力"]],
            on_select=self.on_unit_change,
            bgcolor=ft.Colors.GREY_900,
            color=ft.Colors.WHITE,
            border_color=ft.Colors.GREY_700,
            text_size=13,
            expand=True,
        )
        self.to_dropdown = ft.Dropdown(
            value="Pa",
            options=[ft.dropdown.Option(u) for u in UNIT_CATEGORIES["圧力"]],
            on_select=self.on_unit_change,
            bgcolor=ft.Colors.GREY_900,
            color=ft.Colors.WHITE,
            border_color=ft.Colors.GREY_700,
            text_size=13,
            expand=True,
        )
        self.conversion_preview = ft.Text(
            value="0 atm = 0 Pa",
            color=ft.Colors.AMBER_200,
            size=13,
        )
        self.converter_panel = ft.Container(
            visible=False,
            bgcolor=ft.Colors.GREY_900,
            border_radius=12,
            padding=10,
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Row(
                        controls=[
                            self.category_dropdown,
                            ft.Button(
                                content="入替",
                                on_click=self.swap_units,
                                bgcolor=ft.Colors.BLUE_GREY_700,
                                color=ft.Colors.WHITE,
                            ),
                        ]
                    ),
                    ft.Row(
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            self.from_dropdown,
                            ft.Text("→", color=ft.Colors.WHITE, size=16),
                            self.to_dropdown,
                        ],
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            self.conversion_preview,
                            ft.Button(
                                content="変換実行",
                                on_click=self.apply_conversion,
                                bgcolor=ft.Colors.ORANGE,
                                color=ft.Colors.WHITE,
                            ),
                        ],
                    ),
                ],
            ),
        )

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Button(
                            content="関数",
                            on_click=self.toggle_func_panel,
                            bgcolor=ft.Colors.TEAL_700,
                            color=ft.Colors.WHITE,
                        ),
                        ft.Button(
                            content="単位換算",
                            on_click=self.toggle_converter_mode,
                            bgcolor=ft.Colors.BLUE_GREY_800,
                            color=ft.Colors.WHITE,
                        ),
                        self.sub_info,
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Column(
                    spacing=2,
                    horizontal_alignment=ft.CrossAxisAlignment.END,
                    controls=[
                        self.expression,
                        self.result,
                    ],
                ),
                self.func_panel,
                self.converter_panel,
                ft.Row(
                    controls=[
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(
                            content="0", expand=2, on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )
        self.update_preview()

    def toggle_func_panel(self, e):
        self.func_panel.visible = not self.func_panel.visible
        if self.func_panel.visible:
            self.sub_info.value = "関数パネル表示 (deg)"
        else:
            self.sub_info.value = "モード: 通常 (deg)"
        self.update()

    def sci_button_clicked(self, e):
        func_name = e.control.content
        val = self.get_current_number()
        if val is None:
            self.result.value = "Error"
            self.expression.value = ""
            self.reset()
            self.update()
            return

        try:
            disp_val = self.format_converted(val)
            res = apply_scientific_func(func_name, val)
            formatted = self.format_converted(res)
            self.expression.value = f"{func_name}({disp_val})"
            self.result.value = formatted
            self.operand1 = float(formatted)
            self.new_operand = True
            self.sub_info.value = f"{func_name}({disp_val})"
        except (ValueError, OverflowError):
            self.result.value = "Error"
            self.expression.value = ""
            self.reset()

        self.update_preview()
        self.update()

    def toggle_converter_mode(self, e):
        self.converter_panel.visible = not self.converter_panel.visible
        if self.converter_panel.visible:
            self.sub_info.value = "モード: 単位換算"
            self.update_preview()
        else:
            self.sub_info.value = "モード: 通常 (deg)"
        self.update()

    def on_category_change(self, e):
        category = self.category_dropdown.value
        units = UNIT_CATEGORIES[category]
        self.from_dropdown.options = [ft.dropdown.Option(u) for u in units]
        self.to_dropdown.options = [ft.dropdown.Option(u) for u in units]
        self.from_dropdown.value = units[0]
        self.to_dropdown.value = units[1] if len(units) > 1 else units[0]
        self.update_preview()
        self.update()

    def on_unit_change(self, e):
        self.update_preview()
        self.update()

    def swap_units(self, e):
        old_from = self.from_dropdown.value
        self.from_dropdown.value = self.to_dropdown.value
        self.to_dropdown.value = old_from
        self.update_preview()
        self.update()

    def get_current_number(self) -> float | None:
        if self.result.value in ("Error", ""):
            return None
        try:
            return float(self.result.value)
        except ValueError:
            return None

    def format_converted(self, num: float) -> str:
        rounded = round(num, 8)
        if abs(rounded - round(rounded)) < 1e-9:
            return str(int(round(rounded)))
        return f"{rounded:.6g}"

    def update_preview(self):
        val = self.get_current_number()
        cat = self.category_dropdown.value
        u_from = self.from_dropdown.value
        u_to = self.to_dropdown.value
        if val is None or not cat or not u_from or not u_to:
            self.conversion_preview.value = "変換不可"
            return
        converted = convert_unit(val, cat, u_from, u_to)
        self.conversion_preview.value = (
            f"{self.format_converted(val)} {u_from} = {self.format_converted(converted)} {u_to}"
        )

    def apply_conversion(self, e):
        val = self.get_current_number()
        cat = self.category_dropdown.value
        u_from = self.from_dropdown.value
        u_to = self.to_dropdown.value
        if val is None or not cat or not u_from or not u_to:
            return
        converted = convert_unit(val, cat, u_from, u_to)
        formatted = self.format_converted(converted)
        self.expression.value = f"{self.format_converted(val)} {u_from} → {u_to}"
        self.result.value = formatted
        self.operand1 = float(formatted)
        self.operator = None
        self.new_operand = True
        self.sub_info.value = f"{cat}: {u_from} → {u_to}"
        self.update_preview()
        self.update()

    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")
        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.expression.value = ""
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else:
                self.result.value = self.result.value + data

            # 演算子選択後の2つ目の数値入力中なら「7 + 3」のように式を更新
            if self.operator is not None:
                op1_str = self.format_converted(self.operand1)
                self.expression.value = f"{op1_str} {self.operator} {self.result.value}"
            else:
                self.expression.value = self.result.value

        elif data in ("+", "-", "*", "/"):
            current_val = float(self.result.value)
            if self.operator is not None and not self.new_operand:
                calc_res = self.calculate(self.operand1, current_val, self.operator)
                self.result.value = str(calc_res)
                if self.result.value == "Error":
                    self.operand1 = 0
                    self.expression.value = ""
                    self.operator = None
                    self.new_operand = True
                else:
                    self.operand1 = float(self.result.value)
                    self.operator = data
                    self.new_operand = True
                    self.expression.value = f"{self.format_converted(self.operand1)} {data}"
            else:
                self.operand1 = current_val
                self.operator = data
                self.new_operand = True
                self.expression.value = f"{self.format_converted(self.operand1)} {data}"

        elif data in ("="):
            if self.operator is not None:
                op1_str = self.format_converted(self.operand1)
                op2_val = float(self.result.value)
                op2_str = self.format_converted(op2_val)
                calc_res = self.calculate(self.operand1, op2_val, self.operator)
                if str(calc_res) == "Error":
                    self.expression.value = f"{op1_str} {self.operator} {op2_str} ="
                    self.result.value = "Error"
                else:
                    self.expression.value = f"{op1_str} {self.operator} {op2_str} ="
                    self.result.value = str(calc_res)
            self.reset()

        elif data in ("%"):
            val = float(self.result.value)
            self.expression.value = f"{self.format_converted(val)}%"
            self.result.value = str(self.format_number(val / 100))
            self.reset()

        elif data in ("+/-"):
            val = float(self.result.value)
            if val > 0:
                self.result.value = "-" + str(self.result.value)
            elif val < 0:
                self.result.value = str(self.format_number(abs(val)))
            if self.operator is not None and not self.new_operand:
                self.expression.value = (
                    f"{self.format_converted(self.operand1)} {self.operator} {self.result.value}"
                )
            elif self.operator is None:
                self.expression.value = self.result.value

        self.update_preview()
        self.update()

    def format_number(self, num):
        if num % 1 == 0:
            return int(num)
        else:
            return num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)
        elif operator == "-":
            return self.format_number(operand1 - operand2)
        elif operator == "*":
            return self.format_number(operand1 * operand2)
        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return self.format_number(operand1 / operand2)
        return operand2

    def reset(self):
        self.operator = None
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"
    calc = CalculatorApp()
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)