---
title: "What’s the n in Bn?"
date: "2026-12-29"
excerpt: "For years, I thought of Bp and Bn in Android Binder as positive and negative."
tags:
  - "Android"
draft: false
---

I was brushing up on Android Binder recently, and seeing `Bp` and `Bn` took me back to 2017, when I first came across them.

I knew `Bp` was the client-side **p**roxy and `Bn` was the server-side stub, but for years I thought of them as **p**ositive and **n**egative. It made sense to me since requests flow from client to server, much like conventional current flows from positive to negative.

The _p_ was obvious, but I always wondered how you got an _n_ out of _stub_. Somehow, I never bothered to look it up until now. Turns out it stands for [**n**ative](https://android.googlesource.com/platform/frameworks/native/+/refs/tags/android-15.0.0_r1/libs/binder/rust/src/binder.rs#726)! I suppose you could say the service is native to the process it runs in. To a client in another process, that same service is remote, so the client gets a proxy.
