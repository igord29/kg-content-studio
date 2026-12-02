# Postiz: is it worth it for UnitedSets?

Researched Dec 2, 2026, from the Postiz GitHub repo (gitroomhq/postiz-app), docs.postiz.com and open GitHub issues.

## Short answer

**Yes, use Postiz Cloud: the Standard plan, $29 a month for 5 channels.** It can post one video to YouTube, TikTok, Instagram and Facebook in a single step, and it has an API, a command-line tool and an MCP server. So the same pipeline that builds the Shorts could also schedule them.

**Don't self-host it.** Self-hosting means getting your own developer apps approved by TikTok, Meta and Google. TikTok's review in particular looks blocked for "posting to my own account" use (GitHub issue #2297), which would leave your TikTok posts stuck as private.

## What it does for us

| Need | Postiz |
|---|---|
| Post one video to YouTube, TikTok, Instagram and Facebook at once | Yes. One post request can target several channels, each with its own settings. |
| YouTube title, description and tags | Yes, plus a custom thumbnail and the "made for kids" setting. |
| TikTok caption and privacy | Yes. The cover is a frame picked from the video, not an uploaded image. |
| Instagram Reel caption and cover | Yes. The cover is chosen by timestamp. Needs a professional account linked to a Facebook Page. |
| Facebook Page video | Yes. A custom cover may be ignored (issue #2505). |
| First comment | Instagram only. There's no first comment on YouTube or TikTok, and no pinned comments anywhere. |
| Scheduling and a calendar | Yes. |
| Automation | Public API (API key, about 100 new posts an hour on Cloud), a CLI (`npm i -g postiz`), an MCP server, n8n and Make. |
| Analytics | Account-level and per-post numbers for all four platforms. |
| Check that a video meets each platform's specs | **No.** It only checks caption length and the file type (MP4, up to 1 GB). Our QC script stays the spec check. |

## Risks to know about (open issues, Dec 2026)
- **TikTok failures are slow to show:** a failed upload can sit in the queue for about 30 minutes before showing an error (#2369). Check post status after publishing.
- **Covers can be wrong:** the YouTube Shorts cover may end up as an auto-picked frame (#2487), and the Facebook cover may be ignored (#2505). Plan to fix covers by hand in YouTube Studio when they matter.
- **Comments stay manual:** pinned comments and YouTube/TikTok first comments are still done by hand, or added through vidIQ.
- **Kids' content:** these are youth players, so set YouTube "made for kids" correctly on every post.
- **Maturity:** the project is young and changes fast (a release every 2–3 weeks, about 140 open issues), and many issues have no maintainer reply.

## How it would plug into our workflow
1. Start the 7-day trial on postiz.com and connect the YouTube channel, TikTok, the Instagram professional account (linked to the Facebook Page) and the Facebook Page.
2. Create an API key. Store it as a secret, never in the repo.
3. For each finished Short, upload the MP4 with `postiz upload`, then create one post to all four channels with `posts:create`, using the same title, description and tags as the post copy file. Set it to "schedule" or "draft".
4. After publishing, check each post's status, and fix covers or pinned comments by hand where needed.

Once you've started the trial and created a key, I can wire steps 3–4 into the pipeline so every approved Short gets queued automatically. I'll keep the posting step behind your approval, so nothing goes public without a yes from you.
