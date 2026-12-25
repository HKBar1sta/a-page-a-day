# 聯絡 (contacts and shortcuts): specification, 25 December 2026

Status: **first version, 25 December 2026**, on the owner's word: "Make it usable first ... make it updatable later". `docs/SPEC.md` is version 2's and stays as it is.

**Built differently from the text below:**
- No trial page. 家人設定 has a second way of opening WhatsApp and YouTube (方法一, 方法二) in case the first fails.
- 緊急 999 stands at the top left of 聯絡, not at the end, so that it is found without scrolling. The page that asks has no address; 返回聯絡 stands where 緊急 999 stood, so a double tap cannot dial.
- 複製聯絡人 and 貼上聯絡人 also serve to send the people from one phone to another. Changes to someone already there show the old and the new, and are made only where ticked.
- A half-filled form is kept until 儲存 or 取消. The full number is shown while typing. 微信上的名字 and 最常用的方法 are asked only when they matter.
- 上移 only, no move down; delete asks first and cannot be undone; no page before 家人設定; fifty people at most.

**Not tried on an iPhone:** every outward link, coming back from each, the photo picker, copying and pasting, and the steps given for calls in WhatsApp and 微信 (from memory).

**Asked for by the owner:** one place where the reader presses a button to call someone or open another app, because one app is easier to teach than several.

**Kind of design:** an app; more of the design already chosen (`docs/DESIGN.md`), not a new direction. Same floor as `docs/SPEC.md`.

## 1. Decided

| Point | Decision | By |
|---|---|---|
| Where | A section inside 每日一頁, not a second icon | Owner |
| Way in | A sixth place in the bottom menu, and a large block near the top of the front page | Owner |
| Ways to call | Ordinary phone, WhatsApp, WeChat | Owner |
| WeChat | Shows a reminder of whom to look for, then opens WeChat | Owner |
| People | Photo and name, up to 8 | Owner |
| Where the details are kept | Typed in on the phone, and kept on that phone only | Owner |
| Other buttons | WhatsApp messages, YouTube, weather, 999 | Owner |
| Everything marked (default) below | Lead's choice, open to change | Claude |

## 2. Main tasks

1. Call a person by phone. Done when the iPhone's own call question or call screen shows. From the front page: at most 聯絡, then 打電話.
2. Open a person's WhatsApp chat. Done when that chat is open.
3. Find a person in WeChat. Done when WeChat is open and the reader knows whom to look for.
4. Open the weather or YouTube, and come back.
5. A family member adds a person with a photo. Done when the person shows on 聯絡 and is still there after the app is closed and opened.

## 3. First step of the build: a trial on a real iPhone

Nothing below has been tried on an iPhone, and the feature rests on it. Before building the section, make `try.html`: a plain page with one box for a number (never stored or sent) and one button for each candidate link. The owner opens it on an iPhone **from a home-screen icon**, since links may behave differently there than in Safari, and says what each did.

| Button | Candidates | What is known |
|---|---|---|
| Phone | `tel:<number>` | Apple documents the link. Its pages are old; whether iOS asks first is to be seen |
| WhatsApp | `https://wa.me/<number>`; `whatsapp://send?phone=<number>` | WhatsApp documents the first: digits only, with country code. It opens the chat; no documented link starts a call. The second is from memory |
| WeChat | `weixin://` | From memory. No documented link to one person's chat was found |
| YouTube | `https://www.youtube.com/`; `youtube://` | From memory. The first may open inside the page and not in the app |
| Weather | `https://www.hko.gov.hk/tc/home.htm` | The Observatory's Chinese page, seen in a search result only |

Also note: how to come back from each to 每日一頁, and whether the page is still where it was.

`try.html` holds no name or number. It goes on the public site only on the owner's word, does not touch `index.html`, and is removed after the trial. A link that fails is dropped or replaced here before the build. **999 is not on the trial page and is never dialled in a test.**

## 4. Pages

**聯絡** (`#/call`), in order:
- One block for each person: photo, name in large type, then their buttons in words: 打電話, WhatsApp, 微信. Only the ways that were set up are shown. The way marked as usual comes first and is the full-width main button (default).
- The WhatsApp button serves both messages and calls, since both start from the chat. A line under it says so: 打開對話後，可以按電話圖示通話 (check against the present WhatsApp).
- 其他: 天氣, YouTube.
- 緊急求助 999, set apart at the end. It opens a page of its own (`#/call/999`): 要致電 999 嗎？, with 致電 999 and a 返回 of the same size. Nothing dials without that second press.
- A small text link at the very end: 家人設定.
- No people yet: 還未加入聯絡人。請家人幫忙設定。 and a button to 家人設定. 其他 and 999 show all the same.

**微信** (`#/call/wx/<id>`): photo, the person's name *as it appears in WeChat*, three numbered steps in large type (打開微信; 找這個名字; the call steps, checked against the present WeChat), and the button 打開微信.

**家人設定** (`#/call/set`): opens on a plain page, 這一頁給幫忙設定的家人使用, with 返回 as the main button and 繼續設定 as the lesser one. No password (default): the aim is that she does not wander in, and nothing in it can be lost by one press.
- Add, change, move up, move down, delete. Delete asks first, and can be undone until the page is left.
- Fields: name; phone number; which ways; the usual way; name in WeChat; photo.
- Numbers: spaces, dashes and brackets are taken out. Eight digits are read as Hong Kong and given 852. Anything else must start with + and a country code. The number is shown back in groups before saving. WhatsApp gets digits only.
- 試一試 opens each way, so that the person setting up can check it there.
- 複製備份 copies the people, without photos, as text to keep somewhere private; 貼上備份 puts them back, after showing what will change. It is needed if the icon is ever deleted or the phone replaced. The page says plainly that the copy holds phone numbers.

**Front page:** a block 聯絡 directly above 疊牌. The first screen keeps the date, 字體 and the 疊牌 button at all three sizes, as `docs/DESIGN.md` requires.

**Menu:** 首頁 · 聯絡 · 故事 · 舊事 · 填字 · 遊戲 (default order). Six places are about 65px wide on a phone 390 wide and 53px at 320. Every one stays at least 44px, on one line, at 特大. If it does not fit at 320, stop and tell the owner; do not shrink the letters.

## 5. Stored on the phone

- `mryy.people`: a list of `{id, name, tel, ways, first, wx}`. `mryy.face.<id>`: that person's photo. Both new; no present key is touched.
- Photos are cut square, made at most 480px, and saved as JPEG through a canvas, which also drops the place and date hidden in a photo. Aim at under 80 KB each, so eight stay well inside the usual limit of about 5 MB (from memory).
- `store.set` falls back to memory when the phone is full. Here that would look saved and then vanish, so setup checks `store.full` and says that it was **not** saved. A failed photo never loses the name and number.
- People that cannot be read are kept aside, not overwritten, as the games do with `bad.<game>`.

## 6. Privacy and safety

- No name, number or photo in the code, tests, pictures, `docs/` or commits. Tests use plainly invented people, and numbers that cannot be real.
- The page sends nothing. The number goes only to the app that the reader opens.
- **Shared storage:** every page under `hkbar1sta.github.io` can read what this page stores. So no other site on that address may load outside scripts. To be written into `CLAUDE.md` with the build.
- Rule 8 (no outside scripts, fonts or trackers) stands: these are links that she presses, not things the page loads.
- A page cannot promise that a call goes through. 999 can always be dialled from the iPhone's own Phone app, and she should be shown that as well.

## 7. Tests

Links are checked by their address and are never opened. Number reading (8 digits, +, spaces, wrong input); each way shown only when set; 999 needs two presses; add, change, move, delete, undo; copy and paste back; storage full; unreadable data; people still there after a reload; a photo made small; saved progress from the live version untouched. Layout at 320, 375, 390 and 430 wide, three text sizes, light and dark, with 0, 1 and 8 people, long names and no photo. Then a real iPhone, by the owner.

## 8. Not included

Changing contacts from afar; reading the iPhone's own contacts; starting a WhatsApp or WeChat call directly; FaceTime; Assistive Access on the iPad (whether a web page can be used there is still not known).

## 9. Sources

Phone links: Apple, URL Scheme Reference (archived). WhatsApp: faq.whatsapp.com/5913398998672934. Home-screen icons opening as web apps in iOS 26: webkit.org, News from WWDC25. All read through search results on 25 December 2026, not page by page.
