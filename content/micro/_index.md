---
title: 便利贴
layout: micro
outputs: [html]
# 便利贴只显示在这一页，不单独生成页面
cascade:
  - target:
      kind: page
    build:
      render: never
      list: local
---
