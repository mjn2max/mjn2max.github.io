---
title: "{{ replace .File.ContentBaseName "-" " " | title }}"
description: "One short line about the app"
date: {{ .Date }}
draft: true
categories: [Utilities] # from the list in hugo.toml
platforms: [iPhone, iPad]
app_store: "" # the number in the App Store link; empty shows "Soon"
price: Free
# featured: 1 # position on Home
# updates:
#   - version: "1.1"
#     notes: "What changed."
---

What the app does, in a sentence or two.
