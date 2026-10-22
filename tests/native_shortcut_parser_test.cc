// Copyright 2026 Lokesh. Original contributions: all rights reserved.
// Exercise the exact header consumed by native UI, without linking Chromium.
#include "project_l/keyboard_shortcuts.h"
#include <cstdlib>
#include <iostream>
#include <string>

int main() {
  size_t checks = 0;
  auto check = [&](bool pass) {
    ++checks;
    if (!pass) { std::cerr << "Shortcut validation case " << checks << " failed\n"; std::exit(1); }
  };
  for (auto input : {"Cmd+Shift+P", "cmd+shift+p", " Cmd + Shift + P ",
                     "Cmd+Option+Shift+F", "cmd+alt+f", "Shift+Cmd+P"}) {
    auto parsed = l_browser::ParseShortcut(input);
    check(parsed.has_value());
    check(l_browser::ParseShortcut(l_browser::FormatShortcut(*parsed)) == parsed);
  }
  for (auto input : {"", "P", "Cmd+P", "Shift+P", "Option+P", "Ctrl+Shift+P",
                     "Cmd+Ctrl+Shift+P", "Cmd+Shift+1", "Cmd+Shift+F1", "Cmd+Shift+Space",
                     "Cmd+Shift+", "+Cmd+Shift+P", "Cmd++Shift+P", "Cmd+Cmd+Shift+P",
                     "Cmd+Shift+Shift+P", "Cmd+Option+Alt+P", "Cmd+Shift+P+Q",
                     "Cmd+Shift+PP", "Cmd+Shift+é", "Cmd+Shift+P\n",
                     "Cmd+Shift+P\t", "Cmd+Shift+P+", "Cmd+Hyper+P"}) {
    check(!l_browser::ParseShortcut(input));
  }
  check(!l_browser::ParseShortcut(std::string(65, ' ')));
  check(!l_browser::ParseShortcut(std::string("Cmd+Shift+P\0Q", 13)));
  for (char key = 'A'; key <= 'Z'; ++key) {
    for (int modifiers = 1; modifiers < 4; ++modifiers) {
      const l_browser::KeyboardShortcut original{key, !!(modifiers & 1), !!(modifiers & 2)};
      check(l_browser::ParseShortcut(l_browser::FormatShortcut(original)) == original);
    }
  }
  check(l_browser::ParseShortcut(l_browser::kCommandsShortcut) !=
        l_browser::ParseShortcut(l_browser::kFocusShortcut));
  std::cout << checks << " native shortcut grammar/round-trip cases passed (not browser runtime)\n";
}
