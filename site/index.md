---
layout: home
hero:
  name: CeeUI
  text: A UI toolkit in CeeSafe
  tagline: Immediate mode, styled Tailwind-fashion, drawn by its own renderer. One app for macOS, Windows, Linux, iOS, Android and the web.
  image:
    src: /dashboard.png
    alt: The CeeUI demo's dashboard
  actions:
    - theme: brand
      text: Getting started
      link: /guide/getting-started
    - theme: alt
      text: What CeeUI is
      link: /guide/introduction
    - theme: alt
      text: GitHub
      link: https://github.com/CeeSafe/CeeUI
features:
  - title: A frame is a function
    details: The app declares its window each frame from its own state, and what the user did comes back as the controls' results. An idle window runs no frames.
  - title: Written as SwiftUI is, if you like
    details: VStack, HStack, Text, Button and their modifiers draw the same elements as CeeUI's calls, with the app's own state and no view tree to keep.
  - title: Nothing to install but the compiler
    details: Layout, the renderer, fonts, shaping, bidirectional text and the controls are CeeSafe code in this repository.
  - title: Text for every script
    details: OpenType shaping, Indic scripts, Arabic joining, bidirectional lines, colour emoji and the system's fonts as fallbacks.
  - title: Read by screen readers
    details: VoiceOver, NVDA, Orca and TalkBack read an app's lists, tabs, menus and tables on every system, and ARIA on the web.
---
