# Appendix: evidence, calculations and validation

## A. Idea brief (research-planning agent)

- founder statement: A social app that helps adult indoor climbers in Pittsburgh find compatible climbing partners based on gym, availability, experience and discipline.
- product: A social app that helps adult indoor climbers in Pittsburgh find compatible climbing partners based on gym, availability, experience and discipline
- target customer: Adult indoor climbers
- problem: Finding compatible climbing partners
- customer job: Find people to climb with
- geography: Pittsburgh
- stage: idea
- payer: consumer
- business model: -
- archetype: consumer_app
- network product: True
- venue: gym
- category: climbing partner matching app
- interpretation flags: none

## B. Assumptions map (most important first)

| ID | Hypothesis | Importance | Evidence | Questions |
|---|---|---|---|---|
| H-D1 | We believe that Adult indoor climbers in Pittsburgh experience 'Finding compatible climbing partners' often enough to want a dedicated solution. | 3 | supported (1 supporting, 0 contradicting, 0 neutral) | Q-C1, Q-C2 |
| H-D2 | We believe that Adult indoor climbers would choose this over what they use today to Find people to climb with. | 3 | none (0 supporting, 0 contradicting, 0 neutral) | Q-C2, Q-K2 |
| H-D3 | We believe that enough Adult indoor climbers in Pittsburgh will take part at the same gym and time for the product to be useful from the first weeks (cold start). | 3 | supported (1 supporting, 0 contradicting, 0 neutral) | Q-D1, Q-D2, Q-M1 |
| H-V1 | We believe that users will pay for it (or that another payer will). | 3 | none (0 supporting, 0 contradicting, 0 neutral) | Q-W1 |
| H-V2 | We believe that the reachable market in Pittsburgh is large enough to support the business. | 2 | none (0 supporting, 0 contradicting, 0 neutral) | Q-M1 |
| H-V3 | We believe that early users can be reached at low cost through existing channels. | 2 | supported (1 supporting, 0 contradicting, 0 neutral) | Q-D1 |
| H-F1 | We believe that a small team can build the first version with standard, affordable components. | 1 | none (0 supporting, 0 contradicting, 0 neutral) | Q-F1 |
| H-F2 | We believe that trust, safety and privacy can be handled without heavy moderation costs. | 2 | none (0 supporting, 0 contradicting, 0 neutral) | Q-F2 |

## C. Research questions and findings

### Q-C1 Do Adult indoor climbers actually experience the problem 'Finding compatible climbing partners'? In what situations and how often?

- Status: partly answered; attempts: 1
- Query (seed): site:reddit.com Find people to climb with -> 8 results, 2 relevant
- Query (seed): Adult indoor climbers Find people to climb with forum -> 8 results, 8 relevant
- Query (seed): Find people to climb with -> 8 results, 0 relevant
- Query (seed): Find people to climb with easy Adult indoor climbers -> 8 results, 0 relevant
- Evidence packet: E108 (reddit.com), E109 (reddit.com), E43 (nivaclimb.com), E3 (nivaclimb.com), E53 (tiktok.com), E20 (climbing.com)
- Q-C1-F1 [estimate | explicit_assumption | finding | supports] Finding climbing partners is a common issue, especially in uneven numbers, according to Reddit posts. - sources: E108, E109; types: forum_community; flags: single website
- Q-C1-F2 [fact | partially_supported | finding | supports] Climbing apps like NIVA and Gora are designed to help find partners, indicating the problem is significant enough to warrant dedicated solutions. - sources: E43, E53; types: blog_other
- Unknown: The evidence does not provide specific details on how often adult indoor climbers in Pittsburgh experience this problem or the exact frequency in that particular location.

### Q-C2 How do Adult indoor climbers currently Find people to climb with, and what is wrong with those ways?

- Status: not answered by the evidence; attempts: 1
- Query (seed): how do you Find people to climb with reddit -> 8 results, 4 relevant
- Query (seed): best way to Find people to climb with Pittsburgh -> 8 results, 8 relevant
- Query (seed): Find people to climb with works fine without an app -> 8 results, 6 relevant
- Evidence packet: E144 (reddit.com), E145 (mountainproject.com), E146 (facebook.com), E109 (reddit.com), E142 (meetup.com), E141 (climbingbuddy.org)
- Unknown: The evidence does not show the frequency of the need to find compatible climbing partners or the preference of adult indoor climbers for a dedicated app over current methods.

### Q-W1 Is there evidence that Adult indoor climbers spend money to Find people to climb with? What do they say about paying?

- Status: not answered by the evidence; attempts: 1
- Query (seed): climbing partner matching app worth paying for reddit -> 8 results, 6 relevant
- Query (seed): climbing partner matching app subscription price review -> 8 results, 2 relevant
- Query (seed): climbing partner matching app should be free -> 8 results, 8 relevant
- Evidence packet: E144 (reddit.com), E146 (facebook.com), E157 (reddit.com), E149 (mountainproject.com), E160 (mountainproject.com), E142 (meetup.com)
- Unknown: The evidence does not show whether users are willing to pay for a service to find climbing partners or if they currently spend money on such services.

### Q-R1 How do comparable products make money and at what prices?

- Status: not answered by the evidence; attempts: 1
- Query (seed): climbing partner matching app pricing premium plan -> 8 results, 8 relevant
- Query (seed): Gora pricing -> 8 results, 0 relevant
- Query (seed): ClimbingLoop pricing -> 8 results, 0 relevant
- Query (seed): site:crunchbase.com climbing partner matching app -> 8 results, 2 relevant
- Evidence packet: E44 (goraclimb.com), E46 (goraclimb.com), E71 (climbingloop.com), E72 (play.google.com), E43 (nivaclimb.com), E141 (climbingbuddy.org)
- Q-R1-F1 [estimate | explicit_assumption | finding | supports] ClimbingLoop and Climbing Buddy offer freemium models, allowing users to find climbing partners for free with some premium features available for purchase. - sources: E71, E141; types: blog_other, official_vendor
- Unknown: The evidence does not provide specific pricing information for the freemium models or other pricing strategies used by these apps.

### Q-O1 What do comparable companies spend on key roles (engineering, sales) and what funding have similar startups raised?

- Status: not answered by the evidence; attempts: 1
- Query (seed): site:glassdoor.com climbing partner matching app software engineer salary -> 8 results, 8 relevant
- Query (seed): site:crunchbase.com climbing partner matching app startup funding -> 8 results, 7 relevant
- Query (seed): climbing partner matching app startup raises funding -> 1 results, 1 relevant
- Query (seed): site:crunchbase.com climbing partner matching app funding -> 8 results, 0 relevant
- Query (seed): site:glassdoor.com climbing partner matching app engineer salary -> 8 results, 0 relevant
- Query (seed): climbing partner matching app startup funding round crunchbase -> 0 results, 0 relevant
- Query (seed): climbing partner matching app app subscription price app store -> 8 results, 0 relevant
- Evidence packet: E217 (news.crunchbase.com), E198 (news.crunchbase.com), E202 (crunchbase.com), E189 (glassdoor.com), E190 (glassdoor.com), E201 (crunchbase.com)
- Unknown: The evidence does not provide information on the size of the adult indoor climbing market in Pittsburgh, the funding raised by similar startups, or the cost and time required to build the initial version of the app.

### Q-M1 How many climbers are there Pittsburgh, or how many gyms and members, as a basis for a bottom-up market estimate?

- Status: not answered by the evidence; attempts: 1
- Query (seed): gyms climbing partner matching app Pittsburgh -> 8 results, 8 relevant
- Query (seed): number of Adult indoor climbers Pittsburgh -> 8 results, 3 relevant
- Query (seed): climbing partner matching app Pittsburgh -> 0 results, 0 relevant
- Evidence packet: E223 (nytimes.com), E21 (uncw.edu), E161 (climbing.com), E141 (climbingbuddy.org), E44 (goraclimb.com), E218 (climbingbuddy.org)
- Unknown: The evidence does not provide specific numbers of climbers or gyms in Pittsburgh. It mentions that indoor rock climbing is a fast-growing sport but does not give local statistics or member counts.

### Q-D1 Where do Adult indoor climbers Pittsburgh gather or look for this today (groups, clubs, venues, events, online communities)?

- Status: answered; attempts: 1
- Query (seed): Adult indoor climbers climbing partner matching app group Pittsburgh -> 0 results, 0 relevant
- Query (seed): climbing partner matching app club meetup Pittsburgh -> 8 results, 8 relevant
- Evidence packet: E146 (facebook.com), E142 (meetup.com), E108 (reddit.com), E144 (reddit.com), E231 (mountainproject.com), E160 (mountainproject.com)
- Q-D1-F1 [fact | partially_supported | broader_context | supports] Facebook groups are a platform where climbers can post and find climbing partners. - sources: E146; types: forum_community
- Q-D1-F2 [fact | partially_supported | broader_context | supports] Meetup groups provide a space for climbers to meet and climb together. - sources: E142; types: forum_community
- Q-D1-F3 [fact | partially_supported | finding | supports] Reddit forums are used by climbers to find partners for outdoor climbing. - sources: E144; types: forum_community
- Note: Q-D1-F1 is not about Pittsburgh; kept as context only
- Note: Q-D1-F2 is not about Pittsburgh; kept as context only
- Unknown: The evidence does not show the frequency or success rate of finding compatible partners through these channels, nor the specific gym locations and availability preferences of the climbers.

### Q-F1 Which technical components does the first version of 'social app that helps adult indoor climbers in' need, and which can be bought or reused?

- Status: not answered by the evidence; attempts: 1
- Query (seed): search and matching app architecture backend -> 8 results, 7 relevant
- Query (seed): search and matching API service pricing -> 8 results, 3 relevant
- Evidence packet: E237 (fiftyfivetech.io), E241 (linkedin.com), E254 (fiftyfivetech.io), E238 (wezom.com), E239 (hackernoon.com), E240 (appinventiv.com)
- Q-F1-F1 [fact | partially_supported | off_question | supports] The app can leverage geospatial search and real-time messaging, which are common in rental and flatmate matching apps. - sources: E237; types: blog_other
- Q-F1-F2 [estimate | explicit_assumption | finding | supports] Hybrid app architecture can match the performance and reliability of native apps with strong API integration. - sources: E241; types: blog_other
- Note: Q-F1-F1 does not address this question (feasibility); not used
- Unknown: The evidence does not specify the exact technical components needed, such as specific backend services, authentication methods, or integration details.

### Q-X1 Why have similar products failed or shut down?

- Status: not answered by the evidence; attempts: 1
- Query (seed): climbing partner matching app startup shut down why -> 8 results, 8 relevant
- Query (seed): climbing partner matching app failed lessons -> 8 results, 8 relevant
- Evidence packet: E276 (climbing.com), E161 (climbing.com), E141 (climbingbuddy.org), E45 (nivaclimb.com), E223 (nytimes.com), E218 (climbingbuddy.org)
- Unknown: The evidence does not mention the reasons why similar products failed or shut down, nor does it provide data on user preferences or the frequency of the problem among adult indoor climbers in Pittsburgh.

### Q-K2 What do users of Gora and ClimbingLoop dislike or wish were different?

- Status: not answered by the evidence; attempts: 1
- Query (seed): Gora app reviews (run search budget)
- Query (seed): ClimbingLoop app reviews (run search budget)
- Query (seed): Gora reddit (run search budget)
- Evidence packet: E72 (play.google.com), E1 (goraclimb.com), E41 (goraclimb.com), E231 (mountainproject.com), E53 (tiktok.com), E71 (climbingloop.com)
- Unknown: Specific complaints or unmet needs of current users for Gora or ClimbingLoop are missing.

### Q-D2 How do products that depend on many active users solve the cold-start problem when they launch in one place?

- Status: not answered by the evidence; attempts: 1
- Query (seed): cold start problem community app launch one city (run search budget)
- Query (seed): how climbing partner matching apps get first users (run search budget)
- Evidence packet: E23 (rei.com), E186 (wilmingtonrockgym.com), E187 (wilmingtonrockgym.com), E221 (vervar.am), E271 (climbing.com), E275 (climbing.com)
- Q-D2-F1 [estimate | explicit_assumption | off_question | neutral] Indoor climbing gyms can attract a growing community of climbers. - sources: E186, E187; types: blog_other
- Q-D2-F2 [estimate | explicit_assumption | off_question | neutral] Climbers can help and encourage each other, forming a community. - sources: E186, E187; types: blog_other
- Note: Q-D2-F1 does not address this question (distribution); not used
- Note: Q-D2-F2 does not address this question (distribution); not used
- Unknown: The evidence does not provide specific data on the number of active climbers in Pittsburgh or the likelihood of a social app being useful from the first weeks.

### Q-F2 What trust, safety and privacy measures does a product where people Find people to climb with need (e.g. visibility of location and schedules, blocking, reporting)?

- Status: not answered by the evidence; attempts: 1
- Query (seed): climbing partner matching app safety features block report (run search budget)
- Query (seed): location sharing privacy app best practices (run search budget)
- Evidence packet: E43 (nivaclimb.com), E115 (highrock.in), E219 (belaybuddy.app), E46 (goraclimb.com)
- Unknown: Specific trust, safety, and privacy measures such as visibility of location and schedules, blocking, and reporting mechanisms are missing.

## D. Economics: assumptions, calculations and sensitivity

| Assumption | Value | Range | Basis | Uncertainty | Rationale | Sources |
|---|---|---|---|---|---|---|
| price_monthly | 8.0 $/paying user/month | 4.0 to 16.0 | rule_of_thumb | high | no price evidence was found; placeholder typical of a low-cost consumer app subscription | - |
| paying_share | 0.04 share of active users who pay | 0.02 to 0.08 | rule_of_thumb | high | freemium consumer apps usually convert a low single-digit share of active users; not measured for this idea | - |
| payment_fee | 0.15 share of price | 0.03 to 0.3 | rule_of_thumb | low | app-store commission for small developers' subscriptions (check the stores' current terms); web payments cost ~3% | - |
| variable_cost | 0.1 $/active user/month | 0.05 to 0.5 | rule_of_thumb | medium | hosting, notifications and storage for a light mobile app | - |
| fixed_monthly[solo_bootstrapped] | 150.0 $/month | 105.0 to 225.0 | scenario_choice | medium | design/no-code or own code, app-store and domain fees, low-cost hosting tier, basic tools | - |
| mvp_cash[solo_bootstrapped] | 1500.0 $ | 750.0 to 3000.0 | scenario_choice | high | design/no-code or own code, app-store and domain fees, low-cost hosting tier, basic tools | - |
| fixed_monthly[part_time_team] | 600.0 $/month | 420.0 to 900.0 | scenario_choice | medium | about 150-200 contractor hours for an MVP, plus hosting, tools and a small marketing test budget | - |
| mvp_cash[part_time_team] | 15000.0 $ | 7500.0 to 30000.0 | scenario_choice | high | about 150-200 contractor hours for an MVP, plus hosting, tools and a small marketing test budget | - |
| fixed_monthly[venture_backed] | 24000.0 $/month | 16800.0 to 36000.0 | scenario_choice | medium | two salaries with overhead (~$10k/month each), tools, hosting and paid acquisition tests | - |
| mvp_cash[venture_backed] | 40000.0 $ | 20000.0 to 80000.0 | scenario_choice | high | two salaries with overhead (~$10k/month each), tools, hosting and paid acquisition tests | - |

Formulas: contribution per paying user = price x (1 - payment fee) - variable cost per active user / paying share; break-even paying users = monthly fixed costs / contribution; break-even active users = break-even paying users / paying share; funding to milestone = MVP cash + monthly costs x (MVP months + 6) + experiment budget.

Sensitivity of break-even ACTIVE users (base scenario, monthly costs $150):

| Paying share | price $4 | price $8 | price $16 |
|---|---|---|---|
| 2% | n/a | 4,167 | 873 |
| 4% | 4,167 | 873 | 338 |
| 8% | 873 | 338 | 152 |

Multi-year projection: not produced: price and reachable-market inputs are not evidence-based.

## E. Cross-section checks (decision synthesis)

- X4 The product only works with local density (cold start) (weight 5; hypotheses H-D3; evidence supported): The idea depends on several Adult indoor climbers using it at the same gym and time; usefulness for the first users depends on that. -> Launch must concentrate on one gym or group and seed activity manually; distribution and the MVP scope must be designed for this, and break-even (873 active users in the base scenario) comes much later than usefulness.
- X3 Differentiation from direct competitors is unproven (weight 4; hypotheses H-D2; evidence none): Gora, ClimbingLoop, memoryBlue already address the same need; no evidence shows why Adult indoor climbers would switch. -> The founder needs a specific reason to switch (a job the incumbents do badly) before investing in the build.
- X5 Willingness to pay is unverified (weight 4; hypotheses H-V1; evidence none): No evidence shows users paying for this; the $8.00/month used in the economics is a placeholder. -> Pricing must be treated as a hypothesis to test, not a plan; volumes below change with it.
- X6 Reachable market is unknown (weight 3; hypotheses H-V2; evidence none): No count of Adult indoor climbers in Pittsburgh was found, so the base scenario's break-even of 873 active users cannot be checked against the market. -> Count the reachable customers bottom-up before assuming any customer base; the financials assume none.
- X7 Lean economics are small but reachable only with validated demand (weight 2; hypotheses H-V1, H-V2; evidence none): In the solo founder, bootstrapped scenario, about 35 paying users (873 active) cover the $150 monthly costs; reaching the next milestone needs about $3,300. -> A salaried team multiplies the required volume (see the scenarios); stay lean until demand and payment are shown.
- X8 Trust and privacy need design, not just features (weight 2; hypotheses H-F2; evidence none): Sharing schedules or locations with others creates safety and privacy risks. -> Default to friends-only visibility, block/report, and minimal location data in the MVP.

## F. Report checks

- Numbers checked in the memo: 53; untraced: none
- Contradictions with computed results: none
- Evidence mode: live

## G. Method

The research-planning agent restates the idea and builds an assumptions map (desirability, viability, feasibility; Strategyzer assumptions mapping). Each research question is answered from a small evidence packet (at most two items per website, preferred source types first) by one narrow extraction call; code validates every finding (support, source independence, geography, question fit). The synthesis rules, economics and experiments are deterministic. Frameworks: Y Combinator's idea-evaluation questions, Sequoia's business-plan outline, Strategyzer's assumptions mapping.

## H. Sources

- **E1** [ClimbingLoop App Alternative | Climbing Partner App - Gora](https://goraclimb.com/climbingloop-app) *(relevant)*: "Comparing ClimbingLoop and other climbing partner apps ? Gora helps climbers find nearby partners , sessions, trips, and direct chats in one place. Download on the App Store Get it on Google Play."
- **E33** [Top 10 Climb Consulting Alternatives & Competitors - G2](https://www.g2.com/products/climb-consulting/competitors/alternatives) *(weak)*: "The best Climb Consulting alternatives are KlientBoost, memoryBlue, and INFUSE. Find top-ranking free & paid apps similar to Climb Consulting for your Lead Generation Companies needs."
- **E43** [Climbing Partners wanted — and found: A Community Journey in Chamonix | NIVA (excerpt)](https://nivaclimb.com/2025/08/21/climbing-partners-found-chamonix/#p10) *(relevant)*: "lfway up a slab. Matching those qualities matters more than matching grades. That’s where NIVA sits. The app is not merely a list of users, events or routes;"
- **E53** [Просмотров: 1M. Смотрите видео на тему « Climb App » в TikTok.](https://www.tiktok.com/discover/climb-app?lang=ru-RU) *(relevant)*: "Gora is the new climbing app built to change finding partners easier than ever. No more endless group chats, missed sessions or cancelled plans."
- **E71** [Climbing Loop - Apps for climbers](https://climbingloop.com/) *(relevant)*: "Climbing is not just a sport; it's a way of life. We understand the challenges climbers face, and we are committed to building solutions that enhance your climbing experience."
- **E108** [How do you find climbing partners? : r/climbergirls - Reddit](https://www.reddit.com/r/climbergirls/comments/17esnng/how_do_you_find_climbing_partners/) *(relevant)*: "In my area, most people join classes as pairs or groups who already know each other. They're not looking for new belay partners, and expect to climb with others only if the teacher requires them to…"
- **E109** [Best ways to find a climbing partner? How did you guys find ...](https://www.reddit.com/r/Mountaineering/comments/rsek4r/best_ways_to_find_a_climbing_partner_how_did_you/) *(relevant)*: "The idea of having one lifelong bestie climbing partner is a nice warm fuzzy fantasy, but it's not how life works for most of us."
- **E141** [Find a Climbing Partner in Pittsburgh, PA | Climbing Buddy](https://www.climbingbuddy.org/climbing-partners/pittsburgh) *(relevant)*: "Browse climbers near Pittsburgh matched by grade compatibility, shared gym, and schedule. Message your match, pick a crag or gym, and go climbing. It's that simple."
- **E142** [ASCEND Pittsburgh Meetup](https://www.meetup.com/meetup-group-phmiaybj/) *(relevant)*: "2 hours ago · All skill levels are welcome, so don't be shy. We look forward to meeting others that we can climb with, whether indoors or outdoors."
- **E144** [26M Outdoor climbing partners around Pittsburgh, PA ... - Reddit](https://www.reddit.com/r/ClimbingPartners/comments/h8wxmo/26m_outdoor_climbing_partners_around_pittsburgh/) *(relevant)*: "26 (M) looking to find climbing partners around Pittsburgh for outdoor climbing . I'm willing to travel a bit to various crags. I'd like to learn sport…"
- **E146** [PA Climbing And Bouldering | Hey all, I’m looking for ...](https://www.facebook.com/groups/1450139291684725/posts/27966374262967867/) *(relevant)*: "Sep 13, 2026 · I just moved to Pittsburgh and climb regularly at Ascend. I’m hoping to connect with weekend climbing partners for outdoor climbing nearby, and I’d also be open to trips to WV."
- **E186** [Wilmington Rock Gym | Indoor Rock Climbing (excerpt)](https://www.wilmingtonrockgym.com/#p0) *(relevant)*: "Wilmington Rock Gym | Indoor Rock Climbing top of page NEW AND UPCOMING: We will be closed Thursday, Nov 26th! Check out our all new Rockin' Tots program on Tuesdays!! Check out our new Teacher…"
- **E187** [Wilmington Rock Gym | Indoor Rock Climbing (excerpt)](https://www.wilmingtonrockgym.com/#p1) *(relevant)*: "ent where climbers will help and encourage each other. Join us and be a part of a growing community. More Info NEW CLIMBERS Everyone was a beginner once! We’ll teach you everything you need to know…"
- **E220** [Climb Partner App | Find Climbing Partners Near You | Gora](https://goraclimb.com/climb-partner-app) *(relevant)*: "Looking for a climb partner app ? Gora helps climbers find nearby partners, active sessions, trips, climbing profiles, and direct chat."
- **E237** [Building a Rental and Flatmate Matching Platform - FiftyFive Tech](https://fiftyfivetech.io/building-a-rental-and-flatmate-matching-platform/) *(irrelevant)*: "FiftyFive developed an end -to- end rental and flatmate matching app for the client, covering product strategy, architecture , UI/UX, backend engineering, integrations, security, and deployment."
- **E241** [Hybrid App Architecture : The Ultimate Guide to Modern Mobile App ...](https://www.linkedin.com/pulse/hybrid-app-architecture-ultimate-guide-modern-mobile-ais-technolabs-xvuxc) *(irrelevant)*: "On the backend side, modern app backend architecture usually includes: Cloud servers.When supported by strong API integration, scalable app backend architecture , and thoughtful system design, hybrid…"

276 sources were collected; 16 are cited above. All are in the JSON with relevance scores.

## I. Runtime and models

- Workflow: questions-v2; models: {'main': 'qwen2.5:7b-instruct', 'fast': 'qwen2.5:7b-instruct'}; elapsed: 210 s.
- Tokens (est.): prompt ~30172, reply ~4684, total ~34856; LLM wall time 162.96 s (78% of run).
- Tokens (API usage): prompt 23312, completion 3712, total 27024.
- main model: 1 calls, 0 incomplete replies, largest prompt ~524 tokens, 0 over context.
- fast model: 24 calls, 0 incomplete replies, largest prompt ~3357 tokens, 0 over context.
- Budget: 60 min; context 4096 tokens; reply ceiling 1600.

## J. Agent decisions

