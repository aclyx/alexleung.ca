---
title: "Dropout as Shared-Parameter Bagging"
date: "2026-03-07"
updated: "2026-10-12"
excerpt: "With dropout, you can approximate the average prediction of many neural networks without training each one separately. They share the same weights."
coverImage: "/assets/blog/dropout-as-implicit-bagging/cover.webp"
coverAlt: "Illustration of Alex drawing glowing neural network diagrams beside an open Deep Learning book"
tags:
  - "Deep Learning"
  - "Book Notes"
series: "Deep Learning Notes"
seriesOrder: 3
---

What I found most useful in [Chapter 7 of _Deep Learning_](https://www.deeplearningbook.org/contents/regularization.html) was the comparison between dropout and bagging. It gave me a way to think about dropout beyond just adding noise during training.

## Dropout approximates model averaging

With bagging, you train models on resampled data and average their predictions to reduce variance. Training and running that many neural networks separately gets expensive.

During training, dropout uses a random binary mask to switch off some of the units. Different masks give us different subnetworks that share weights. At inference time, the full network approximates their combined predictions. In general, you don’t get an exact average.

With dropout off, all the units are available again. To account for that, the [original dropout paper](https://www.jmlr.org/papers/v15/srivastava14a.html) scales down the weights at inference. [PyTorch](https://docs.pytorch.org/docs/stable/generated/torch.nn.Dropout) uses inverted dropout. It scales up the activations it keeps during training, so there’s nothing to rescale at inference.

## Changing masks discourages co-adaptation

Suppose two units work particularly well together. The next time we draw a mask, one of them might have to get by without the other.

Since the subnetworks share weights, a feature that works with many different partners has an advantage over one that depends on a particular partner. That’s one way dropout regularizes the network.
