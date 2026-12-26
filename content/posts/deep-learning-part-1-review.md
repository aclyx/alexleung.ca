---
title: "Math Foundations for Deep Learning"
date: "2026-02-07"
updated: "2026-10-25"
excerpt: "Part I of Deep Learning shows two ways to fit the same line. One starts with squared errors and the other with an assumption about the noise."
coverImage: "/assets/blog/deep-learning-part-1-review/cover.webp"
coverAlt: "Illustration of Alex studying at a classroom desk in front of a chalkboard covered with math"
tags:
  - "Deep Learning"
  - "Book Notes"
series: "Deep Learning Notes"
seriesOrder: 1
---

I recently finished [Part I of _Deep Learning_](https://www.deeplearningbook.org/contents/part_basics.html) by Goodfellow, Bengio, and Courville. I liked how quickly it got me back up to speed on linear algebra, probability, and numerical computation.

## Two ways to look at linear regression

Linear regression in [Chapter 5](https://www.deeplearningbook.org/contents/ml.html) brings linear algebra and probability together. Given the inputs $X$ and the observed outputs $y$, how should we choose the weights $w$?

With least squares, we minimize the sum of squared differences between our predictions $Xw$ and $y$. Setting the gradient to zero gives the normal equations, $X^\top Xw = X^\top y$.

Now suppose the output noise is independent and Gaussian with mean zero and a shared, fixed variance. The log likelihood of observing $y$ is a constant minus a positive multiple of that same sum of squared errors. So the weights that minimize the error also maximize the likelihood.

## Keeping the foundations light

I would’ve liked to spend more time on the proofs. In retrospect, it’s probably good that Part I moves along as quickly as it does. It gives me enough background to move on to the models, where I can see which results I want to come back to.
