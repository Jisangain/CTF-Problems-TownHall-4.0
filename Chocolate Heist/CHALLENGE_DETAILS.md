# Chocolate Heist

## Overview
- **Challenge Name:** Chocolate Heist
- **Category:** Hard
- **Score:** 1500
- **Author:** Jisan Gain
- **Message:** You need to send a chocolate to the owner of the website.
- **Flag:** `FLAG{g1ft3d_ch0c0l4t3_t0_own3r}`

## Hints
| ID | Title | Hint | Cost |
|---|---|---|---:|
| standard | Hint 1 | Is there a way to register as admin? Check the network tab in Chrome dev tools while registering. Are there any fields that stand out? | 50 |
| standard | Hint 2 | `.../home` is the path of the home page. What other URL paths are possible? | 50 |
| standard | Hint 3 | Use a free command line tool like `ffuf` or `gobuster` to brute-force URL routes. You may need multiple wordlists. | 250 |

## Notes
- Challenge appears to use static assets (`static/`).
