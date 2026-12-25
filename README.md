<div align="center">
  <img src="assets/overview.svg" width="100%" alt="GitHub Balance Tracker — balance ledger for @kevxcode and @kevindepro10-cool. Combined GitWorth estimate: $23,498 on Day 1, $27,813 on Day 2, $28,099 on Day 3 and Day 4, $30,210 on Day 5. Day 5: @kevxcode $12,600, @kevindepro10-cool $17,610. Estimates only." />
</div>

**GitHub Balance Tracker** is a daily visual log of the GitWorth estimates shown for two GitHub accounts — **@kevxcode** and **@kevindepro10-cool** — captured as screenshots and summed up day by day.

> [!NOTE]
> The dollar amounts are GitWorth estimates displayed in the screenshots. They are not confirmed account balances or realizable market values.

## At a glance

| Snapshot | @kevxcode | @kevindepro10-cool | Combined |
| :--- | ---: | ---: | ---: |
| **Day 1 — December 19, 2026** | $7,088 | $16,410 | $23,498 |
| **Day 2** | $10,475 | $17,338 | $27,813 |
| **Day 3** | $10,761 | $17,338 | $28,099 |
| **Day 4** | $10,761 | $17,338 | $28,099 |
| **Day 5** | $12,600 | $17,610 | $30,210 |
| **Change, Day 1 → Day 5** | **+$5,512** | **+$1,200** | **+$6,712 (+28.6%)** |

## Daily log

### Day 1 — December 19, 2026

| @kevxcode | @kevindepro10-cool |
|:---:|:---:|
| ![Day 1 — @kevxcode: $7,088, 0.5% of torvalds](assets/Tag_1/Tag_1_kevxcode.png) | ![Day 1 — @kevindepro10-cool: $16,410, 1.2% of torvalds](assets/Tag_1/Tag_1_kevindepro10-cool.png) |
| **$7,088** | **$16,410** |
| 0.5% of torvalds | 1.2% of torvalds |

**Combined value — Day 1:** $7,088 + $16,410 = **$23,498**

### Day 2

| @kevxcode | @kevindepro10-cool |
|:---:|:---:|
| ![Day 2 — @kevxcode: $10,475, 0.8% of torvalds](assets/Tag_2/Tag_2_kevxcode.png) | ![Day 2 — @kevindepro10-cool: $17,338, 1.3% of torvalds](assets/Tag_2/Tag_2_kevindepro10-cool.png) |
| **$10,475** | **$17,338** |
| 0.8% of torvalds | 1.3% of torvalds |

**Combined value — Day 2:** $10,475 + $17,338 = **$27,813** *(up $4,315 from Day 1)*

### Day 3

| @kevxcode | @kevindepro10-cool |
|:---:|:---:|
| ![Day 3 — @kevxcode: $10,761, 0.8% of torvalds](assets/Tag_3/Tag_3_kevxcode.png) | ![Day 3 — @kevindepro10-cool: $17,338, 1.3% of torvalds](assets/Tag_3/Tag_3_kevindepro10-cool.png) |
| **$10,761** | **$17,338** |
| 0.8% of torvalds | 1.3% of torvalds |

**Combined value — Day 3:** $10,761 + $17,338 = **$28,099** *(up $286 from Day 2)*

### Day 4

| @kevxcode | @kevindepro10-cool |
|:---:|:---:|
| ![Day 4 — @kevxcode: $10,761, 0.8% of torvalds](assets/Tag_4/Tag_4_kevxcode.png) | ![Day 4 — @kevindepro10-cool: $17,338, 1.3% of torvalds](assets/Tag_4/Tag_4_kevindepro10-cool.png) |
| **$10,761** | **$17,338** |
| 0.8% of torvalds | 1.3% of torvalds |

**Combined value — Day 4:** $10,761 + $17,338 = **$28,099** *(unchanged from Day 3)*

### Day 5

| @kevxcode | @kevindepro10-cool |
|:---:|:---:|
| ![Day 5 — @kevxcode: $12,600, 0.9% of torvalds](assets/Tag_5/Tag_5_kevxcode.png) | ![Day 5 — @kevindepro10-cool: $17,610, 1.3% of torvalds](assets/Tag_5/Tag_5_kevindepro10-cool.png) |
| **$12,600** | **$17,610** |
| 0.9% of torvalds | 1.3% of torvalds |

**Combined value — Day 5:** $12,600 + $17,610 = **$30,210** *(up $2,111 from Day 4)*

## How it works

- **Source:** the GitWorth estimate shown for each account, as captured in the daily screenshots ([GitWorth](https://my.gitworth.workers.dev)).
- **Cadence:** one snapshot per day, stored in `assets/Tag_<day>/` with one PNG per account.
- **Combined value:** the two account estimates added together for a single running total.
- **Automation:** a scheduled OpenCode automation runs daily, downloads both GitWorth cards, adds one new day per calendar day (in Europe/Berlin time) to this log, and refreshes the overview chart.

## Adding more days

The scheduled automation adds each new day automatically. To add or backfill a day manually, create a folder named `assets/Tag_X/` using the next day number, save both screenshots inside it as `Tag_X_kevxcode.png` and `Tag_X_kevindepro10-cool.png`, then add a new section above this one:

~~~markdown
### Day X — Month DD, YYYY

| @kevxcode | @kevindepro10-cool |
|:---:|:---:|
| ![Day X — @kevxcode: $., .% of torvalds](assets/Tag_X/Tag_X_kevxcode.png) | ![Day X — @kevindepro10-cool: $., .% of torvalds](assets/Tag_X/Tag_X_kevindepro10-cool.png) |
| **$.** | **$.** |
| .% of torvalds | .% of torvalds |

**Combined value — Day X:** $. + $. = **$.**
~~~

## Repository layout

```text
assets/
  Tag_1/ … Tag_5/      daily screenshots, one per account
  overview.svg         combined-value chart used at the top
data/
  history.json         recorded values for every day
scripts/
  add_day.py           adds the next day (cards, README, history, chart)
  capture_cards.mjs    downloads the GitWorth cards via Playwright
  overview.py          regenerates overview.svg from history.json
  run_daily.ps1        scheduled runner used by the automation (entry, commit, push)
  fonts/               embedded fonts for the overview chart
README.md              this log
website.txt            link to GitWorth
```

<div align="center"><sub>GitHub Balance Tracker · maintained by <a href="https://github.com/kevxcode">@kevxcode</a> · estimates only</sub></div>
