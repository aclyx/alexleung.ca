---
title: "Structure and Optimization in Deep Networks"
date: "2026-02-15"
updated: "2026-10-25"
excerpt: "Adding layers to a neural network can sometimes reduce the number of parameters it needs to represent the same function."
coverImage: "/assets/blog/structural-reasoning-about-deep-networks/cover.webp"
coverAlt: "Illustration of Alex studying neural network diagrams beside a lake"
tags:
  - "Deep Learning"
  - "Book Notes"
series: "Deep Learning Notes"
seriesOrder: 2
---

What struck me in [Chapter 6 of _Deep Learning_](https://www.deeplearningbook.org/contents/mlp.html) was that knowing a feedforward network can represent a function only gets me so far. I still have to figure out how many parameters it takes and whether I can find the right values through training.

## The width of a single hidden layer

When the Universal Approximation Theorem applies, it tells us there’s a network with a single hidden layer that can approximate the function as closely as we like. It doesn’t tell us how many units we’ll need or whether training will find the right weights.

For some functions built by composing simpler ones, a network with a single hidden layer may need exponentially many units. A deeper network can reuse intermediate results, so it can represent the same function with far fewer parameters.

## Why keep two linear layers?

If there’s no nonlinearity between two linear layers, we can multiply their weight matrices together and get a single linear layer. Keeping the two matrices separate gives us a way to limit the number of parameters.

Suppose we write a weight matrix $W \in \mathbb{R}^{m \times n}$ as $W = AB$ with $A \in \mathbb{R}^{m \times r}$ and $B \in \mathbb{R}^{r \times n}$. The intermediate layer has just $r$ units. When $r \ll \min(m, n)$, the two matrices together have far fewer entries than $W$. The trade-off is that the rank of $W$ can’t exceed $r$.

The same idea shows up in LoRA, a way of adapting large language models. There, it’s the update to the weight matrix that we write as the product of two smaller matrices. The weight matrix itself can have full rank.

## Softplus vs ReLU

Softplus and ReLU are two nonlinear activation functions we can put between layers. I expected softplus to make the network easier to train.

That intuition came from smooth optimization. Softplus is differentiable everywhere and its derivative is never zero. ReLU is flat for negative inputs and isn’t differentiable at zero.

In the experiments Chapter 6 cites, ReLU outperformed softplus. The chapter points out that for positive inputs, ReLU has a constant derivative of one, so the activation passes the gradient through unchanged. For negative inputs it returns zero. Which units are active depends on the input, so each input effectively selects a subnetwork. I’d put too much weight on smoothness.
