---
title: "Solving AC Load Flow with Newton–Raphson in the Browser"
date: "2026-11-07"
excerpt: "Changing one load can shift voltages across the grid. I find it much easier to see what’s happening on a diagram than in the equations."
coverImage: "/assets/blog/ac-load-flow-newton-raphson/cover.webp"
coverAlt: "The Load Flow Analysis tool showing a three-bus single-line diagram with power-flow arrows between the slack, generator, and load buses"
tags:
  - "Power Systems"
draft: false
---

If I change the load at one point on a power grid, what happens to the voltage everywhere else?

I built [Load Flow Analysis](/experimental/load-flow/) so I could try it in my browser. I find it much easier to get a feel for the equations when I can change a load and see the new voltages and power flows on the diagram right away.

This calculation is called AC load flow, or power flow. A bus is a point where lines, generators, or loads connect. Given the generator settings and what the loads draw, we want to find the steady-state voltage magnitude and phase angle at each bus and the power flowing through each line.

That’s hard to work out by hand. Each bus adds two nonlinear equations, and its voltage depends on its neighbors’ voltages. A realistic network can have thousands of unknowns to solve for at once.

## The power flow equations

The line impedances give us the admittance matrix $Y$, which relates bus currents to voltages through $I = YV$. With one voltage fixed as a reference, we could find the other voltages in one linear solve if we knew the currents.

But what we know about a load is how much power it draws. The equations use the net power injected at each bus, so we subtract demand from generation.

Complex power at bus $i$ is voltage times the complex conjugate of the current. Substitute the expression for current and the unknown voltages multiply each other.

$$
\begin{aligned}
S_i = P_i + jQ_i &= V_i I_i^* \\
&= V_i \sum_j Y_{ij}^* V_j^*
\end{aligned}
$$

Separating the real and reactive parts, with $Y_{ij} = G_{ij} + jB_{ij}$ and $\theta_{ij} = \theta_i - \theta_j$, gives two real equations for every bus:

$$
\begin{aligned}
P_i &= \sum_j |V_i||V_j| \big( G_{ij}\cos\theta_{ij} \\
&\qquad\qquad + B_{ij}\sin\theta_{ij} \big) \\
Q_i &= \sum_j |V_i||V_j| \big( G_{ij}\sin\theta_{ij} \\
&\qquad\qquad - B_{ij}\cos\theta_{ij} \big)
\end{aligned}
$$

The equations are nonlinear because they multiply unknown voltage magnitudes by sines and cosines of unknown angles.

## PQ, PV, and slack buses

Each bus has two equations and four quantities to account for, $|V|$, $\theta$, $P$, and $Q$. Which two we specify depends on what’s connected to the bus.

- **PQ (load) bus:** The load tells us how much real and reactive power to subtract, so we know $P$ and $Q$. We solve for $|V|$ and $\theta$.
- **PV (generator) bus:** The generator’s real power setpoint and any local load give us $P$. We also specify $|V|$. We solve for $\theta$, and $Q$ is whatever it takes to hold that voltage.
- **Slack bus:** $|V|$ and $\theta$ are given. $P$ and $Q$ come out of the solution.

The slack bus is there for two reasons. Only angle differences appear in the equations, so we need one bus to define zero. We also don’t know how much real power the lines will lose until we know the voltages. One source has to make up the difference.

We use the equations whose left side we know, $P$ at every PV and PQ bus and $Q$ at every PQ bus. That leaves one unknown angle for every bus except the slack and one unknown magnitude for every PQ bus. Once we have the voltages at both ends of a line, we can calculate the power flowing through it.

## Solving the equations with Newton–Raphson

Start with a guess for the unknown voltage magnitudes and angles. Plug them into the power flow equations and compare the results with the values we specified. The difference is called the mismatch.

$$
\begin{aligned}
\Delta P_i &= P_i^{\text{spec}} - P_i(\theta, |V|) \\
\Delta Q_i &= Q_i^{\text{spec}} - Q_i(\theta, |V|)
\end{aligned}
$$

To improve the guess, we need to know how sensitive the calculated powers are to small changes in the angles and magnitudes. The Jacobian $J$ collects those partial derivatives of $P$ and $Q$.

$$
J = \begin{bmatrix} \partial P/\partial\theta & \partial P/\partial|V| \\ \partial Q/\partial\theta & \partial Q/\partial|V| \end{bmatrix}
$$

At each Newton–Raphson iteration, we solve this linear system for a correction to our guess.

$$
J \begin{bmatrix} \Delta\theta \\ \Delta|V| \end{bmatrix}
=
\begin{bmatrix} \Delta P \\ \Delta Q \end{bmatrix}
$$

We add the correction to the guess and recalculate the mismatch and Jacobian at the new point.

The tool works in per unit. In the reference cases, 1 pu of voltage is nominal and 1 pu of power is 100 MVA. A flat start puts unknown magnitudes at 1 pu and unknown angles at zero. The solver allows up to 30 iterations and reports convergence when the largest absolute mismatch is at most $10^{-6}$ pu.

## Which edits need a new solution?

Moving a bus across the diagram shouldn’t change the voltage anywhere. Moving the load slider should.

`LoadFlowWorkspace` keeps the network and bus positions together in the editor state. Choosing one of the seven reference cases or an empty network replaces that state. Five of the cases are standard benchmark networks of 9 to 118 buses, adapted from MATPOWER.

![Data flow through the tool. Reference cases and user edits feed the editor state. toLoadFlowCase reduces it to the electrical model as a JSON string called modelKey, and the load slider scales that into the model. The solver validates the model and runs Newton–Raphson on the main thread. A converged check then passes results to the single-line diagram, summary strip, and tables. A dashed path carries bus positions and selection from the editor state straight to the single-line diagram, with no solve.](/assets/blog/ac-load-flow-newton-raphson/solver-architecture.webp)

`toLoadFlowCase` leaves out bus positions and the current selection. I turn the result into a JSON string, `modelKey`, so I can reuse the electrical model until that string or the slider setting changes.

The slider scales every load’s $P$ and $Q$ together and leaves generator $P$ setpoints fixed. The slack bus makes up the difference in real power, including any change in line losses.

## The solver runs during render

There’s no Run button. I call `runLoadFlow` inside a `useMemo`, so when the model changes, the solver runs during render on the main thread, without a worker.

![Sequence diagram with four participants: the user, the workspace, the solver, and the single-line diagram. Moving the load slider makes the workspace scale loads and call the solver, which validates the case, builds Y, and takes a flat start. It then iterates up to 30 times, calculating P and Q, stopping if the mismatch is at most 10 to the minus 6 pu, solving the Jacobian, and updating angles and voltages, before computing line flows. The workspace passes converged voltages and flows to the diagram. Dragging a bus sends a new position to the workspace, where modelKey is unchanged, so the last result is reused and the diagram only reroutes its lines.](/assets/blog/ac-load-flow-newton-raphson/load-slider-sequence.webp)

On an Apple M4 in Chromium, a slider step takes about 50 ms when the 118-bus case converges. If I just drag a bus, its position changes in the editor state but `modelKey` stays the same. There’s nothing to solve again.

## Reading the single-line diagram

A single-line diagram draws each balanced three-phase circuit as one line. In the tool, each bus is a card showing its type, voltage magnitude, and angle relative to the slack bus. Its color shows a voltage band, a visual guide rather than an equipment limit. Real power is drawn in solid blue and reactive power in dashed purple, together or one at a time.

In the default three-bus network, select the Load Bus and open “Edit selected element” below the diagram. The tool only shows the current solution, so note the voltage at that bus before and after each change.

Try reducing the reactive load by 30 MVAr. Reset the network and reduce the real load at the same bus by 30 MW instead. The first change raises the voltage more than twice as much as the second.

Each line is drawn as two halves with separate arrows, because the power at its two ends can differ. The tool reports power as positive into the line at each end, following [MATPOWER’s branch convention](https://matpower.org/docs/ref/matpower7.1/lib/idx_brch.html), and the sum of the two is what the line absorbs. In the IEEE 9-bus case below, the arrows on the Bus 2–Bus 8 branch meet in the middle, with reactive power entering from both ends.

![The tool’s IEEE 9-bus diagram in its reactive-power view, with bus cards showing voltages and angles and purple arrows meeting in the middle of the Bus 2–Bus 8 branch](/assets/blog/ac-load-flow-newton-raphson/ieee-9-bus-reactive.webp)

The diagram, including dragging buses and arranging them automatically, was [the harder part of building the tool for me](/blog/small-interactive-tools-with-a-coding-agent/).

## Limits of the tool

With a saved solution, I could shade each bus by how far its voltage moved. That would make the Load Bus comparison much easier.

Editing is awkward, too. I can arrange buses on the diagram, but I have to edit one bus or line at a time in the form below it. That form and the panel for adding and connecting buses both start collapsed. I can’t enter shunt capacitors there, though the solver models the ones in the IEEE cases. It would help to edit the network right on the diagram.

Even healthy voltages can be misleading. At a PV bus, the solver lets the generator supply whatever reactive power $Q$ it takes to hold the voltage. The case data includes reactive power limits, but the solver doesn’t enforce them.

In the IEEE 14-bus case at 150% load, the tool reports “Converged” with every bus at 1.00 pu or above. All four PV generators are past their limits. The one at Bus 2 supplies 101 MVAr against a limit of 50. In a separate calculation with those four held at their limits and the slack bus still unlimited, the voltage at Bus 14 drops to 0.903 pu.

“Converged” tells me the power balances at every bus. It doesn’t tell me whether the generators are within their limits or the lines are within their thermal ratings.

Each bus connects to only a few others, so most of the Jacobian is zero. The solver still uses Gaussian elimination on a dense matrix. That’s fast enough for 118 buses, but the work per iteration grows roughly as the cube of the number of unknowns. With 100 times as many, that’s about a million times the work.

The tool’s cases are small next to the utility models I had seen in PSS/E. I did not try one that large in the browser, and with a dense solver I doubt it would run well.
