# Startup assessment: A social app that helps adult indoor climbers in Pittsburgh 

**The founder's idea (verbatim):** A social app that helps adult indoor climbers in Pittsburgh find compatible climbing partners based on gym, availability, experience and discipline. Payment: Climbers pay a 5 dollar monthly subscription.

Read as: *A social app that helps adult indoor climbers in Pittsburgh find compatible climbing partners based on gym, availability, experience and discipline* for **Adult indoor climbers** in Pittsburgh; stage: **idea**; paying customer: **users**; archetype: **Consumer app (freemium / IAP)**.

## 1. Recommendation: Test before building

**Why:** Independent evidence does not yet show that the problem is real, that people would switch to it, that enough people use it in the same place, or that people would pay.

**Key findings and what they mean**

1. **The product only works with local density (cold start).** The idea depends on several Adult indoor climbers using it at the same gym and time; usefulness for the first users depends on that. *Implication:* Launch must concentrate on one gym or group and seed activity manually; distribution and the MVP scope must be designed for this, and break-even (2,143 active users in the base scenario) comes much later than usefulness.
2. **The customer problem is not yet evidenced.** No independent source shows how often Adult indoor climbers run into 'Finding compatible climbing partners' or how much it matters to them. *Implication:* This is the first thing to establish: it decides whether the rest of the analysis matters.
3. **Free alternatives set the price anchor.** Grimpar, Online forums and community groups are free to use or download, at least in a basic version. *Implication:* A paid product must deliver something these free options do not; the realistic model is freemium or a different payer (e.g. venues or businesses), and the price used in the economics is unproven.
4. **Differentiation from direct competitors is unproven.** Grimpar, MyClimb already address the same need; no evidence shows why Adult indoor climbers would switch. *Implication:* The founder needs a specific reason to switch (a job the incumbents do badly) before investing in the build.
5. **Willingness to pay is unverified.** No evidence shows users paying for this; the $5.00/month used in the economics is the founder's planned price. *Implication:* Pricing must be treated as a hypothesis to test, not a plan; volumes below change with it.

- **Proceed if** the first experiments meet their thresholds (people take part, come back, and show willingness to pay).
- **Modify if** people use it but will not pay (try a different payer such as venues or sponsors) or only a narrower segment comes back.
- **Stop if** few people take part or come back in the pilot even when it is run by hand.

## 2. Customer problem and evidence

*Is the problem real and frequent?* Evidence level: **only weak or indirect evidence**.
- Not found in the evidence: situations where the problem occurs, how often, and how much it matters to them.

*How do they solve it today?*
- Not found in the evidence: current workarounds people actually use and their shortcomings.

*Would they pay?* Evidence level: **only weak or indirect evidence**.
- Not found in the evidence: observed spending or stated willingness to pay by these customers (not vendor prices).

## 3. Competitive landscape and differentiation

- **Grimpar** (direct); price: free basic use.
- **MyClimb** (direct); price: not stated in sources.
- **Online forums and community groups** (substitute); price: free.
- Adjacent (different job, same users): BoulderFIT Hangboard training.

*What users of the alternatives dislike:*
- Not found in the evidence: specific complaints or unmet needs of current users, with the product name.
- **So what:** see key finding 3 (free alternatives set the price anchor).
- **So what:** see key finding 4 (differentiation from direct competitors is unproven).

## 4. Market opportunity and distribution

- Reachable customers in Pittsburgh: **not found in the evidence**. Bottom-up method instead: count the gyms in Pittsburgh, multiply by their members and by the share who find people to climb with; compare with the 2,143 active users the base scenario needs (experiment below).

*Where to reach them first:*
- Facebook groups and Meetup groups are existing channels that can be used to reach adult indoor climbers in Pittsburgh. [[1]](https://www.facebook.com/fb-answers/climbing-community-in-pittsburgh/)[[2]](https://www.meetup.com/meetup-group-phmiaybj/)
- **Cold start:** see key finding 1 (the product only works with local density (cold start)).

## 5. Product feasibility and business economics

*Feasibility:*
- Not found in the evidence: required components, available services or libraries, and hard parts.
- Not found in the evidence: concrete risks and the controls used for them; legal requirements only if stated.

*Economics (deterministic; assumptions and sources in Appendix D):* price $5/month per paying user (founder plan); contribution $2 per paying user per month after fees and variable costs.

| Scenario | MVP cash | Monthly costs | Break-even paying / active users | Funding to next milestone |
|---|---|---|---|---|
| Solo founder, bootstrapped | $1.5K | $150 | 86 / 2,143 | $3.3K |
| Part-time team with a contractor | $15.0K | $600 | 343 / 8,572 | $21.7K |
| Venture-backed team | $40.0K | $24.0K | 13,715 / 342,858 | $260.5K |

- Price is a placeholder, not observed willingness to pay; break-even volumes are only as good as this price.
- Free alternative(s) exist (Grimpar, Online forums and community groups): the paid tier must offer something the free option does not.
- The number of reachable customers in the launch area is unknown, so it is not known whether the break-even volume is achievable.
- Consumer freemium usually has a low paying share; app-store fees (~15–30%) dominate contribution.
- No multi-year projection is shown (price and reachable-market inputs are not evidence-based).

## 6. Most consequential risks

| Risk | Evidence today | Reduced by |
|---|---|---|
| The product only works with local density (cold start) | only weak or indirect evidence | Experiment 2 |
| The customer problem is not yet evidenced | only weak or indirect evidence | Experiment 1 |
| Free alternatives set the price anchor | only weak or indirect evidence | Experiment 3 |
| Differentiation from direct competitors is unproven | no evidence yet | Experiment 2 |
| Willingness to pay is unverified | only weak or indirect evidence | Experiment 3 |
| Reachable market is unknown | no evidence yet | bottom-up count (Section 4) |

## 7. Validation experiments and next steps

**Experiment 1 - We believe that Adult indoor climbers in Pittsburgh experience 'Finding compatible climbing partners' often enough to want a dedicated solution.** (H-D1)

- Segment: Adult indoor climbers in Pittsburgh
- Method: Problem interviews: 12-15 conversations with Adult indoor climbers in Pittsburgh about the LAST time they tried to find people to climb with (past behaviour, not opinions about the idea).
- Metric: share who describe the problem in the last month without prompting, and what they did; **threshold:** at least 6 of 12 describe a recent, specific occurrence
- Cost and time: $0-150 (coffee/gift cards), 1-2 weeks
- If it passes: the problem is real and frequent: design the pilot around the situations they described. If it fails: the problem is rare or mild: change the problem or customer before building.
- Next step: run the participation pilot with the people who described the problem

**Experiment 2 - We believe that enough Adult indoor climbers in Pittsburgh will take part at the same gym and time for the product to be useful from the first weeks (cold start).** (H-D3; also tests H-D2)

- Segment: Adult indoor climbers in Pittsburgh
- Method: Single-gym density pilot: recruit a seed group at one gym in Pittsburgh and run sessions for 4 weeks; count how often a user finds someone to join at a given time.
- Metric: weekly active participants per gym, share of requests that find someone, and share of participants who come back in week 3 (participation and return); **threshold:** at least 30 weekly active participants, at least 50% of requests find someone, and at least 30% of week-1 participants return in week 3
- Cost and time: $100-300 (posters, small incentives), 4 weeks
- If it passes: density is reachable at one location: expand gym by gym. If it fails: activity stays too thin: narrow to existing groups or change the product to work for one user alone.
- Next step: decide the second location only after week-4 numbers

**Experiment 3 - We believe that users will pay for it (or that another payer will).** (H-V1)

- Segment: Adult indoor climbers in Pittsburgh
- Method: Fake-door / pre-sale test: a landing page describing the premium features at $5.00/month, promoted to Adult indoor climbers in Pittsburgh; collect pre-orders or refundable deposits.
- Metric: share of qualified visitors who click 'buy', and who pay a deposit; **threshold:** at least 5% click buy and at least 1% pay a deposit (from 300+ visitors)
- Cost and time: $100-300 in targeted ads, 2 weeks
- If it passes: some will pay: keep the price and plan the paid tier. If it fails: nobody pays: plan a free product with another payer (venues, sponsors) or stop.
- Next step: put the paid tier into the pilot app

**Next 30 days:** run Experiment 1 first; start Experiment 2 only if it passes; do not build beyond a clickable prototype or a manual pilot before the first two pass. Experiment budget: about $600 (solo founder, bootstrapped scenario).

---

**Sources cited** (full evidence log, calculations and validation results are in the appendix)

1. [Climbing Community in Pittsburgh - Facebook](https://www.facebook.com/fb-answers/climbing-community-in-pittsburgh/) (E303)
2. [ASCEND Pittsburgh Meetup](https://www.meetup.com/meetup-group-phmiaybj/) (E304)
