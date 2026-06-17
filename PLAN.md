# PLAN.md — WhatsApp AI + Tech Real-Time News Agent

## 1. Project Overview
This project is a WhatsApp-based AI and tech news agent.

The agent watches trusted AI, tech, startup, research, and developer sources. When an important article or announcement goes live, the agent sends it to the user on WhatsApp.

The agent should also help the user search for news on demand, summarize articles, save articles, and turn articles into LinkedIn posts or blog drafts in a simple, direct, non-AI-sounding writing style.

This is not just a daily digest bot.

This is a real-time watch agent with:

```
1. Priority source monitoring
2. Related coverage discovery
3. Hourly alert limit
4. On-demand search
5. Semantic memory
6. Personalized ranking
7. Writing assistant
```

---

## 2. Main Product Requirement
The user wants:

```
- News from renowned sources like Anthropic, Apple, OpenAI, Google, Meta, NVIDIA, YC, etc.
- Important official updates should be sent as soon as they go live.
- Related coverage should also be found and sent.
- Popular articles, starred repos, famous discussions, and trending posts should be included.
- The agent should not send more than 10 articles per hour.
- If the user asks for something, the agent should search and send relevant results.
- The writing assistant should help draft LinkedIn posts and blogs in a simple, direct style.
```

---

## 3. Product Modes
The agent has 4 main modes.

```
1. Real-Time Watch Mode
2. Related Coverage Mode
3. Hourly Digest / Queue Mode
4. On-Demand Search Mode
```

---

## 4. Mode 1: Real-Time Watch Mode
This mode watches important official sources.

When a new article goes live from a Tier 1 source, the agent should:

```
1. Detect the new article.
2. Store it.
3. Process it.
4. Summarize it.
5. Add it to the alert queue.
6. Send it immediately if the hourly limit allows.
7. If the hourly limit is reached, queue it for the next available slot.
```
Important rule:

```
Tier 1 official updates should never be dropped.
They are either sent immediately or queued.
```

---

## 5. Mode 2: Related Coverage Mode
When an official article goes live, the agent should find related articles and discussions.

Example:

```
Official source:
Anthropic publishes a new Claude update.

Agent should also check:
- Hacker News discussion
- GitHub repos related to the update
- Product Hunt launches
- TechCrunch coverage
- The Verge coverage
- VentureBeat coverage
- Substack analysis
- Medium analysis
- Reddit discussion, optional
```
The agent should group related content into the same story cluster.

Example:

```
Story cluster:
Anthropic Claude Update

Items:
1. Official Anthropic article
2. Hacker News discussion
3. TechCrunch coverage
4. GitHub repo using the new API
5. Substack analysis
```

---

## 6. Mode 3: Hourly Queue Mode
The agent should not send unlimited articles.

The hard limit is:

```
Maximum 10 articles per hour.
```
This means every article candidate goes into an alert queue first.

The queue decides:

```
- send now
- queue for later
- store only
- group with another story
- expire if too old
```
If more than 10 important articles are found in one hour:

```
1. Send highest-priority articles first.
2. Queue Tier 1 official articles for the next available slot.
3. Store lower-priority articles.
4. Include remaining articles in daily or weekly recap.
5. Make all stored articles searchable on demand.
```

---

## 7. Mode 4: On-Demand Search Mode
The user can ask WhatsApp questions like:

```
latest Anthropic
latest Apple AI news
what happened with OpenAI today
send me GitHub trending AI agents
show me YC AI startup news
summarize latest Claude update
find popular posts about Apple Intelligence
draft post from latest Anthropic news
```
The agent should respond by:

```
1. Searching local database first.
2. If not enough results, checking live sources.
3. Running semantic + keyword search.
4. Ranking results.
5. Sending top results to WhatsApp.
6. Allowing follow-up actions like summarize, save, draft post, blog.
```

---

# 8. Source Strategy
The agent should use source tiers.

Source tier decides:

```
- how often the source is checked
- how much trust it has
- whether updates are always sent
- how much ranking boost it gets
```

---

## 9. Tier 1 Sources: Always Watch and Always Send or Queue
These are official or highly trusted sources.

```
OpenAI News
Anthropic News
Apple Newsroom
Apple Developer News
Apple Machine Learning Research
Google DeepMind Blog
Google AI Blog
Meta AI Blog
Microsoft AI Blog
AWS Machine Learning Blog
NVIDIA Technical Blog
Hugging Face Blog
Mistral Blog
Cohere Blog
Perplexity Blog
Vercel Blog
LangChain Blog
LlamaIndex Blog
Cursor Blog
Replit Blog
YC Blog
a16z AI / Infra
Sequoia AI / Startups
```
Policy:

```
- Check frequently.
- Official updates should never be dropped.
- Always store.
- Always summarize.
- Send immediately if under hourly limit.
- Queue if hourly limit is reached.
```
Recommended check frequency:

```
Every 5 minutes
```

---

## 10. Tier 2 Sources: Send if Important or Related
These sources are useful for popularity and related coverage.

```
Hacker News
GitHub
Product Hunt
TechCrunch AI
The Verge AI
VentureBeat AI
MIT Technology Review
IEEE Spectrum
Wired
Axios Tech
CNBC Tech
Bloomberg Tech
The Information
Reddit, optional
Lobsters, optional
```
Policy:

```
Send if:
- related to Tier 1 official news
- highly popular
- highly relevant to user interests
- not duplicate
- not low quality
```
Recommended check frequency:

```
Every 15 minutes
```

---

## 11. Tier 3 Sources: Curated Analysis
These include selected writers, newsletters, blogs, Medium, and Substack.

```
Selected Substack newsletters
Selected Medium authors
Selected Medium publications
Selected independent AI blogs
Selected developer newsletters
Selected startup newsletters
```
Policy:

```
Send if:
- from a trusted author
- relevant to user interests
- useful analysis
- not generic AI hype
- not duplicate
```
Recommended check frequency:

```
Every 30 to 60 minutes
```

---

# 12. Crawling and Fetching Rules
The agent should not blindly scrape the web.

Use this order:

```
1. Official API
2. RSS feed
3. Sitemap
4. Public page fetch
5. Search API, optional
6. Browser scraping only if allowed and necessary
```
Rules:

```
- Prefer APIs and RSS.
- Use public pages only.
- Do not bypass paywalls.
- Do not access login-only content.
- Do not scrape LinkedIn or X directly in version 1.
- Do not store full paid articles.
- Store title, URL, author, source, excerpt, summary, tags, and metadata.
- Respect rate limits.
```

---

# 13. High-Level Architecture

```
                         ┌──────────────────────────┐
                         │  Source Watchers         │
                         │  APIs, RSS, public pages │
                         └────────────┬─────────────┘
                                      │
                                      ▼
                         ┌──────────────────────────┐
                         │  New Article Detector    │
                         │  detects new posts       │
                         └────────────┬─────────────┘
                                      │
                                      ▼
                         ┌──────────────────────────┐
                         │  Article Processor       │
                         │  clean, normalize, dedupe│
                         └────────────┬─────────────┘
                                      │
                                      ▼
                         ┌──────────────────────────┐
                         │  Embedding Pipeline      │
                         │  article + chunk vectors │
                         └────────────┬─────────────┘
                                      │
                                      ▼
                         ┌──────────────────────────┐
                         │  Story Cluster Builder   │
                         │  groups related coverage │
                         └────────────┬─────────────┘
                                      │
                                      ▼
                         ┌──────────────────────────┐
                         │  Rankers                 │
                         │  alert, related, search  │
                         └────────────┬─────────────┘
                                      │
                                      ▼
                         ┌──────────────────────────┐
                         │  Alert Queue             │
                         │  max 10 articles/hour    │
                         └────────────┬─────────────┘
                                      │
                                      ▼
                         ┌──────────────────────────┐
                         │  LLM Summary + Writer    │
                         │  summarize, draft, blog  │
                         └────────────┬─────────────┘
                                      │
                                      ▼
                         ┌──────────────────────────┐
                         │  WhatsApp Agent          │
                         │  send + receive commands │
                         └──────────────────────────┘
```

---

# 14. User Flow

## 14.1 First-Time Setup Flow

```
1. User adds WhatsApp agent number.
2. User sends "start".
3. Agent explains what it does.
4. Agent asks user to choose topics.
5. User selects interests.
6. Agent asks preferred alert level.
7. User sets hourly cap, default 10 articles/hour.
8. Agent asks if Tier 1 sources should always be sent.
9. User confirms.
10. Agent asks for writing style.
11. User chooses simple, direct, no jargon, no buzzwords.
12. Agent confirms setup.
```
Example:

```
User:
start

Agent:
Hey Rutuja, I can watch AI and tech sources for you and send important updates here.

I can track:
1. AI company updates
2. Apple developer news
3. AI agents
4. Developer tools
5. YC/startup news
6. AI research
7. Open-source AI
8. Product launches

Reply with the numbers you care about.

User:
1, 2, 3, 4, 5, 7

Agent:
Got it. I’ll prioritize official AI/company updates, Apple developer news, agents, developer tools, YC/startups, and open-source AI.

Your alert limit is 10 articles per hour.
Tier 1 official updates will always be sent or queued.
```

---

## 14.2 Real-Time Alert User Flow

```
1. Official source publishes a new article.
2. Agent detects it.
3. Agent processes and summarizes it.
4. Agent checks hourly limit.
5. Agent sends it if allowed.
6. User can reply with summarize, save, draft post, blog, show related.
```
Example message:

```
New official update from Anthropic

Title:
Claude update for developers

Why it matters:
This gives developers more control over how Claude handles tool use and coding workflows.

Link:
...

Related coverage:
1. Hacker News discussion
2. TechCrunch article
3. GitHub repo

Reply:
summarize
show related
draft post
save
```

---

## 14.3 On-Demand Search User Flow

```
1. User sends a search query.
2. Agent searches local database.
3. If needed, agent checks live sources.
4. Agent ranks results.
5. Agent sends top results.
6. User can ask for summary or draft.
```
Example:

```
User:
latest Apple AI news

Agent:
Here are the latest Apple AI updates I found:

1. Apple Developer update
Why it matters: ...
Link: ...

2. Apple ML Research post
Why it matters: ...
Link: ...

3. Verge coverage
Why it matters: ...
Link: ...

Reply:
summarize 1
draft post 2
save 3
```

---

# 15. Agent Flow
The agent has two major flows:

```
1. Automatic source monitoring flow
2. User-command flow
```

---

## 15.1 Automatic Source Monitoring Flow

```
1. Scheduler runs source watcher.
2. Watcher checks active sources by tier.
3. New article detector compares latest posts with database.
4. New articles are stored.
5. Article processor cleans metadata.
6. Deduper removes duplicates.
7. Article extractor gets public text or excerpt.
8. Tagger adds topics.
9. Embedding pipeline creates vectors.
10. Story cluster builder groups related articles.
11. Rankers score the article.
12. Alert queue stores article candidate.
13. Queue enforces 10 articles/hour.
14. LLM creates summary for selected articles.
15. WhatsApp sender sends alert.
16. Sent alert is stored in history.
```

---

## 15.2 User-Command Flow

```
1. User sends WhatsApp message.
2. WhatsApp webhook receives it.
3. Backend verifies and stores message.
4. Command router detects intent.
5. Agent loads relevant context.
6. Agent runs the correct action.
7. LLM is called if summary/writing is needed.
8. Response is sent to WhatsApp.
9. Interaction is saved to memory.
```

---

# 16. Ranker Design
The system uses multiple rankers.

```
1. Priority Alert Ranker
2. Related Coverage Ranker
3. On-Demand Search Ranker
4. Diversity Reranker
5. Optional LLM Quality Reranker
```

---

## 16.1 Priority Alert Ranker
Used for deciding what gets sent quickly.

Formula:

```
alert_score =
  source_priority_score
+ freshness_score
+ official_source_boost
+ topic_match_score
+ semantic_similarity_score
+ popularity_score
+ user_feedback_score
- duplicate_penalty
- low_quality_penalty
```
Tier 1 official articles get special rules:

```
If source_tier = 1 and article is new:
  must_send_or_queue = true
```
This means Tier 1 official posts are never dropped.

---

## 16.2 Source Priority Score
Example source priority:

```
OpenAI: 10
Anthropic: 10
Apple: 10
Google DeepMind: 10
Meta AI: 10
Microsoft AI: 9
NVIDIA: 9
Hugging Face: 9
YC: 8
a16z: 8
Hacker News: 8
GitHub: 8
Product Hunt: 7
TechCrunch: 7
The Verge: 7
Substack selected source: 6 to 8
Medium selected source: 5 to 7
Unknown source: 1 to 3
```

---

## 16.3 Freshness Score

```
Published within 15 minutes: +10
Published within 1 hour: +9
Published today: +8
Published yesterday: +5
Published this week: +3
Older than 1 week: +1
```

---

## 16.4 Topic Match Score
User topics:

```
AI agents
LLMs
developer tools
Apple developer tools
AI infra
YC startups
open-source AI
AI product launches
robotics
research papers
startup hiring
```
If article tags match user interests, score increases.

---

## 16.5 Semantic Similarity Score
This uses embeddings.

The agent compares:

```
article_embedding
vs
user_interest_embedding
```
This helps find articles that mean the same thing even if they use different words.

---

## 16.6 Popularity Score
Used mostly for Tier 2 sources.

Signals:

```
Hacker News score
Hacker News comments
GitHub stars
GitHub recent star growth
Product Hunt upvotes
Reddit score/comments, optional
Number of trusted sources covering same story
```

---

## 16.7 User Feedback Score
User actions update ranking.

Positive signals:

```
save
summarize
draft post
blog
more_like_this
show related
clicked/opened, optional
```
Negative signals:

```
not relevant
less like this
mute source
mute topic
ignored repeatedly, optional
```

---

## 16.8 Related Coverage Ranker
Used when a Tier 1 article goes live and the agent searches for related coverage.

Formula:

```
related_score =
  relation_to_official_article
+ source_quality
+ popularity
+ freshness
+ semantic_similarity_to_official_article
+ user_interest_match
- duplicate_penalty
- low_quality_penalty
```

---

## 16.9 On-Demand Search Ranker
Used when the user asks for something.

Formula:

```
search_score =
  keyword_match
+ semantic_similarity
+ source_priority
+ freshness
+ popularity
+ user_preference_match
- duplicate_penalty
```

---

## 16.10 Diversity Reranker
Rules:

```
- Do not send 10 articles about the exact same story separately.
- Group related articles into one alert when possible.
- Do not send more than 2 articles from the same source in one hour unless Tier 1.
- Do not send more than 3 articles about the same company in one hour unless major breaking news.
- Keep a mix of official updates, news coverage, developer discussion, GitHub/product signals, and analysis.
```

---

## 16.11 Optional LLM Quality Reranker
The backend ranker should do most ranking.

Use the LLM only for the top candidates.

Example:

```
1. Backend ranks 300 articles.
2. Top 30 go to LLM quality check.
3. LLM flags hype, weak articles, duplicate angle, or useful analysis.
4. Final 10 go into alert queue.
```

---

# 17. Embedding Design
The system uses embeddings for semantic search, similarity, clustering, and memory retrieval.

Embeddings are not done automatically by the LLM.

The backend calls an embedding model and stores the result in the database.

Use:

```
PostgreSQL + pgvector
```

---

## 17.1 What Gets Embedded
The agent should create embeddings for:

```
1. Article-level text
2. Article chunks
3. User interests
4. Writing samples
5. Saved articles
6. Drafts, optional
7. Story clusters
8. Search queries
```

---

## 17.2 Article-Level Embedding
Every article gets one main embedding.

Input text:

```
Title:
...

Source:
...

Summary:
...

Excerpt:
...

Tags:
...
```

---

## 17.3 Chunk-Level Embedding
Long articles should be split into chunks.

---

## 17.4 User Interest Embeddings
Each user interest gets an embedding.

---

## 17.5 Writing Sample Embeddings
Past LinkedIn posts and blogs should be embedded.

---

## 17.6 Story Cluster Embeddings
Each story cluster gets one embedding.

---

# 18. Semantic Search Design
Semantic search is used in two places.

```
1. Automatic ranking
2. User on-demand search
```

---

## 18.1 Automatic Semantic Matching

---

## 18.2 On-Demand Semantic Search

---

# 19. Context Memory Design
The LLM does not permanently remember everything.

The backend creates memory by storing important information and retrieving it when needed.

---

## 19.1 Short-Term Conversation Memory

---

## 19.2 Alert Memory

---

## 19.3 Preference Memory

---

## 19.4 Writing Style Memory

---

## 19.5 Knowledge Memory

---

## 19.6 Source Memory

---

# 20. How Context Is Used

---

## 20.1 For Alerts

---

## 20.2 For Search

---

## 20.3 For LinkedIn Drafts

---

# 21. Database Design

---

## 21.1 Users

---

## 21.2 Sources

---

## 21.3 Articles

---

## 21.4 Article Chunks

---

## 21.5 Story Clusters

---

## 21.6 Story Cluster Items

---

## 21.7 Alert Queue

---

## 21.8 Sent Alerts

---

## 21.9 Hourly Send Counters

---

## 21.10 User Preferences

---

## 21.11 Feedback

---

## 21.12 Writing Style Rules

---

## 21.13 Writing Samples

---

## 21.14 Drafts

---

# 22. WhatsApp Commands

---

## 22.1 News Commands

---

## 22.2 Article Commands

---

## 22.3 Feedback Commands

---

## 22.4 Writing Commands

---

## 22.5 Settings Commands

---

# 23. Alert Message Format

---

## 23.1 Official Update Alert

---

## 23.2 Related Coverage Alert

---

## 23.3 On-Demand Search Result

---

# 24. LLM Usage

---

# 25. Prompt: Summary

---

# 26. Prompt: LinkedIn Draft

---

# 27. Prompt: Search Answer

---

# 28. Writing Style Memory

---

# 29. Backend Services

---

# 30. Background Jobs

---

## 30.1 Tier 1 Watch Job

---

## 30.2 Tier 2 Watch Job

---

## 30.3 Tier 3 Watch Job

---

## 30.4 Alert Queue Job

---
