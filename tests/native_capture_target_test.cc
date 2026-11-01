// Copyright 2026 Lokesh. Original contributions: all rights reserved.
#include "chrome/browser/ui/sharing_hub/screenshot/capture_target.h"
#include <functional>
#include <cstdlib>
#include <iostream>
int main() {
  int window, other_window, top, bottom;
  const void* owner = &window;
  const void* active = &top;
  bool closing = false;
  int deliveries = 0;
  auto hold = [&] {
    return std::function<void()>([&] {
      if (sharing_hub::IsCaptureTargetCurrent(&window, owner, &top, active, closing))
        ++deliveries;
    });
  };
  auto check = [](bool ok) { if (!ok) std::abort(); };
  auto pending = hold(); active = &bottom; pending(); check(deliveries == 0);
  active = &top; pending = hold(); pending(); check(deliveries == 1);
  pending = hold(); owner = &other_window; pending(); check(deliveries == 1);
  owner = nullptr; pending(); check(deliveries == 1);
  owner = &window; closing = true; pending(); check(deliveries == 1);
  check(!sharing_hub::IsCaptureTargetCurrent(nullptr, nullptr, &top, &top, false));
  check(!sharing_hub::IsCaptureTargetCurrent(&window, &window, nullptr, nullptr, false));
  std::cout << "7 controlled capture delivery cases passed; not browser integration\n";
}
