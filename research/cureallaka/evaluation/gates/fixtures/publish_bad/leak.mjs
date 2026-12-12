// Synthetic leak fixture in ESM source, added 2026-09-21. No real person or post.
// Violates: reddit_user_url, fb_story_or_post_url.
//
// This file exists because .mjs was missing from TEXT_SUFFIXES until 2026-09-21, so
// the Discovery Lab's entire source tree was reported "unreviewable" and never scanned.
// These two rules fire in NO other publish_bad/ fixture, so if .mjs is ever dropped from
// TEXT_SUFFIXES again the self-test fails instead of silently going blind.

export const SOURCES = [
  "https://www.reddit.com/user/fixtureaccount",
  "…=fixture&id=fixture",
];
