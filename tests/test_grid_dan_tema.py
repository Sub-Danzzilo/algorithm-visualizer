
"""Pengujian model grid dan sistem tema."""

import unittest

from ui.theme import DarkTheme, LightTheme


class ThemeTest(unittest.TestCase):
    """Pengujian palet warna tema."""

    REQUIRED_ROLES = {
        "window_bg",
        "panel_bg",
        "canvas_bg",
        "canvas_border",
        "text",
        "muted_text",
        "grid_empty",
        "grid_outline",
        "grid_wall",
        "bar_default",
        "race_title",
        "race_info",
        "race_winner",
        "error_text",
        "code_bg",
        "code_fg",
        "code_highlight",
    }

    def test_both_themes_have_all_required_roles(self):
        """Kedua tema harus memiliki semua warna yang diwajibkan."""
        for theme in (LightTheme(), DarkTheme()):
            with self.subTest(theme=theme.get_name()):
                for role in self.REQUIRED_ROLES:
                    color = theme.get_color(role)

                    self.assertRegex(
                        color,
                        r"^#[0-9A-Fa-f]{6}$",
                    )

    def test_unknown_role_raises_key_error(self):
        """Peran warna yang tidak dikenal harus menghasilkan KeyError."""
        for theme in (LightTheme(), DarkTheme()):
            with self.subTest(theme=theme.get_name()):
                with self.assertRaisesRegex(
                    KeyError,
                    "tidak ditemukan",
                ):
                    theme.get_color("warna_tidak_ada")


if __name__ == "__main__":
    unittest.main()
