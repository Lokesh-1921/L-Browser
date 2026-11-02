// Copyright 2026 Lokesh. Original contributions: all rights reserved.
#include "project_l/search_alias.h"
#include <cstdlib>
#include <iostream>
#include <string>
int main() {
  int checks = 0;
  auto check = [&](bool pass) { ++checks; if (!pass) std::abort(); };
  for (const auto* text : {u"", u"ordinary search", u"@", u"@engine", u"@engine ",
                           u"@ query", u"@engine a\nb", u"@engine a\tb",
                           u"@engine \u202equery", u"@engine \u2066query"}) {
    check(!l_browser::ParseSearchAlias(text));
  }
  auto result = l_browser::ParseSearchAlias(u"@fixture   two words & x=1  ");
  check(result.has_value());
  check(result->keyword == u"fixture");
  check(result->terms == u"two words & x=1");
  result = l_browser::ParseSearchAlias(u"@engine.test 日本語");
  check(result && result->keyword == u"engine.test" && result->terms == u"日本語");
  check(!l_browser::ParseSearchAlias(std::u16string(257, u'x')));
  check(!l_browser::ParseSearchAlias(std::u16string(u"@engine q\0x", 11)));
  check(l_browser::ParseSearchAlias(u"@engine " + std::u16string(248, u'x')).has_value());
  std::cout << checks << " native alias grammar cases passed; URL engine integration separate\n";
}
