<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# The player editor's legends, in English and Japanese

The player editor hides 100 legends. Name your edit player after one,
with the legend's nation and a position in the same group, and he is
built from the legend's template instead of the usual tables. How the
name is matched and what the template holds are in
[`PLAYER_EDITOR.md`](PLAYER_EDITOR.md#the-legends). This doc is the
list: every row of `EDIT_PLAYER.TBB` table 26 with the names that pick
it on both releases.

Players have a guide written from the same data: `LEGENDS.md` in the
LMASTER-Mod repository, with proper capitals, the rows grouped by
position, and the steps to make a legend.

## Reading the table

- **Row** is the row of table 26, and the names are messages 2000:9000
  + row, 9100 + row and 9200 + row of `MES.PAC` (**confirmed**,
  `YRSTPRG.REL 0x1acd0`). Each distinct name is listed once, in that
  order.
- **English** is the PAL release's text, the same in all five
  European languages, exactly as the disc holds it: lower case, with
  every space shown inside the quotes. The game lower-cases the typed
  name, so capitals don't matter, but every other character does.
- **Japanese** is the Japanese release's text (category 2000,
  language 0), in katakana. The game turns half-width kana into
  full-width before it compares (`plMisc_HanZenKana`). No one on the
  project reads Japanese, so these are as the disc holds them.
- **Nation** is byte 0, the nation id in brackets; "any" (0xff) takes
  every nation. **Positions** are bytes 6, 7 and 8; the first must be
  in the same group as the player's main position (GK; LSB, RSB, CB;
  LWB to OM; LWG, RWG, FW). **Foot**, **height** and **weight** are
  bytes 2, 3 and 4. Every legend is 16 years old (byte 1).
- The table holds the retail text. `--mod retail-text` (every LMASTER
  edition) changes 26 English strings: rows 13, 17 and 64 are spelt
  "jurgen kohler", "matthias sammer", "kempes" and "mario kempes", and
  the 21 strings with a leading or trailing space lose it
  ([`LMASTER_MOD.md`](LMASTER_MOD.md#retail-text-fixes)). The Japanese
  text is not changed.

The first match in the order 9000, 9001 ... 9299 wins. So where two
rows share a name, the lower message wins: "jason derrick" is row 92's
first name (9092) and row 93's third (9293, with a trailing space on
the retail disc), and typing it gives row 92.

## The list

Rows 0–77 are real players, rows 78–99 *Captain Tsubasa* characters
under their English dub names.

| Row | English | Japanese | Nation | Positions | Foot | Height, weight |
|---|---|---|---|---|---|---|
| 0 | `"zoff"`, `"dino zoff"` | ゾフ, ディノ ゾフ | Italy (4) | GK | right | 182 cm, 78 kg |
| 1 | `"banks"`, `"gordon banks"` | バンクス, ゴードン バンクス | England (1) | GK | right | 183 cm, 84 kg |
| 2 | `"maier"`, `"sepp maier"` | マイヤー, ゼップ マイヤー | Germany (3) | GK | right | 183 cm, 77 kg |
| 3 | `"yashin"`, `"lev yashin"` | ヤシン, レフ ヤシン | Russia (41) | GK | right | 184 cm, 82 kg |
| 4 | `"vogts"`, `"berti vogts"` | フォクツ, ベルティ フォクツ | Germany (3) | LSB, RSB, CB | right | 168 cm, 67 kg |
| 5 | `"nilton santos"` | ニウトン サントス | Brazil (54) | LSB | left | 181 cm, 79 kg |
| 6 | `"cabrini"`, `"antonio cabrini"` | カブリーニ, アントニオ カブリーニ | Italy (4) | LSB | right | 178 cm, 72 kg |
| 7 | `"brehme"`, `"andreas brehme"` | ブレーメ, アンドレアス ブレーメ | Germany (3) | LSB | right | 176 cm, 72 kg |
| 8 | `"schnellinger"`, `"karl-heinz schnellinger"` | シュネリンガー, カール＝ハインツ シュネリンガー | Germany (3) | LSB, CB | left | 180 cm, 79 kg |
| 9 | `"beckenbauer"`, `"franz beckenbauer"` | ベッケンバウアー, フランツ ベッケンバウアー | Germany (3) | CB, OM | right | 181 cm, 75 kg |
| 10 | `"moore"`, `"bobby moore"` | ムーア, ボビー ムーア | England (1) | CB | left | 178 cm, 72 kg |
| 11 | `"scirea"`, `"gaetano scirea"` | シレア, ガエターノ シレア | Italy (4) | CB | right | 178 cm, 75 kg |
| 12 | `"passarella"`, `"daniel passarella"` | パサレラ, ダニエル パサレラ | Argentina (59) | CB | left | 174 cm, 71 kg |
| 13 | `"kohler"`, `"juurgen kohler"` | コーラー, ユルゲン コーラー | Germany (3) | CB | right | 186 cm, 84 kg |
| 14 | `"krol"`, `"ruud krol"` | クロル, ルート クロル | Netherlands (6) | CB, LSB | right | 182 cm, 80 kg |
| 15 | `"baresi"`, `"franco baresi"` | バレージ, フランコ バレージ | Italy (4) | CB | right | 176 cm, 70 kg |
| 16 | `"popescu"`, `"gheorghe popescu"` | ポペスク, ゲオルゲ ポペスク | Romania (40) | CB, DM | right | 188 cm, 73 kg |
| 17 | `"sammer"`, `"mathias sammer"` | ザマー, マティアス ザマー | Germany (3) | CB, DM | right | 181 cm, 75 kg |
| 18 | `"hierro"`, `"fernando hierro"` | イエロ, フェルナンド イエロ | Spain (5) | CB, DM | right | 187 cm, 84 kg |
| 19 | `"gentile"`, `"claudio gentile"` | ジェンティーレ, クラウディオ ジェンティーレ | Italy (4) | RSB, LSB | left | 182 cm, 76 kg |
| 20 | `"alberto"`, `"carlos alberto"` | アルベルト, カルロス アルベルト | Brazil (54) | RSB | right | 180 cm, 77 kg |
| 21 | `"gerets"`, `"eric gerets"` | ゲレツ, エリック ゲレツ | Belgium (9) | RSB | right | 177 cm, 77 kg |
| 22 | `"djalma santos"` | ジャウマ サントス | Brazil (54) | RSB | right | 172 cm, 73 kg |
| 23 | `"jarni"`, `"robert jarni"` | ヤルニ, ロベルト ヤルニ | Croatia (22) | LWB, LSB, LSM | left | 176 cm, 72 kg |
| 24 | `"facchetti"`, `"giacinto facchetti"` | ファケッティ, ジャチント ファケッティ | Italy (4) | LWB, LSB, LSM | left | 189 cm, 86 kg |
| 25 | `"leonardo"` | レオナルド | Brazil (54) | LWB, LSB, LSM | left | 177 cm, 71 kg |
| 26 | `"tardelli"`, `"marco tardelli"` | タルデリ, マルコ タルデリ | Italy (4) | DM, OM | right | 178 cm, 70 kg |
| 27 | `"falcao"`, `"roberto falcao"` | ファルカン, ロベルト ファルカン | Brazil (54) | DM | right | 183 cm, 73 kg |
| 28 | `"cerezo"`, `"toninho cerezo"` | セレーゾ, トニーニョ セレーゾ | Brazil (54) | DM | right | 181 cm, 73 kg |
| 29 | `"matthaus"`, `"lothar matthaus"` | マテウス, ローター マテウス | Germany (3) | DM, CB, OM | right | 173 cm, 70 kg |
| 30 | `"neeskens"`, `"johan neeskens"` | ニースケンス, ヨハン ニースケンス | Netherlands (6) | DM, RSB | right | 178 cm, 78 kg |
| 31 | `"deschamps"`, `"didier deschamps"` | デシャン, ディデエ デシャン | France (2) | DM | right | 174 cm, 71 kg |
| 32 | `"rijkaard"`, `"frank rijkaard"` | ライカールト, フランク ライカールト | Netherlands (6) | DM, CB | right | 190 cm, 80 kg |
| 33 | `"jorginho"` | ジョルジーニョ | Brazil (54) | RWB, RSB, RSM | right | 175 cm, 69 kg |
| 34 | `"nelinho"` | ネリーニョ | Brazil (54) | RWB, RSB, DM | right | 180 cm, 75 kg |
| 35 | `"amoros"`, `"manuel amoros"` | アモロス, マニュエル アモロス | France (2) | RWB, LWB | right | 174 cm, 76 kg |
| 36 | `"van hanegem"`, `"wim van hanegem"` | ファンハネヘム, ビム ファンハネヘム | Netherlands (6) | LSM, RSM | left | 181 cm, 78 kg |
| 37 | `"sivori"`, `"enrique omar sivori"` | シボリ, エンリケ オマール シボリ | Argentina (59) | LSM, RSM | left | 170 cm, 74 kg |
| 38 | `"edwards"`, `"duncan edwards"` | エドワーズ, ダンカン エドワーズ | England (1) | LSM | left | 185 cm, 82 kg |
| 39 | `"cruyff"`, `"johan cruyff"` | クライフ, ヨハン クライフ | Netherlands (6) | OM, FW | right | 176 cm, 67 kg |
| 40 | `"platini"`, `"michel platini"` | プラティニ, ミシェル プラティニ | France (2) | OM | right | 178 cm, 74 kg |
| 41 | `"charlton"`, `"bobby charlton"` | チャールトン, ボビー チャールトン | England (1) | OM, FW | left | 173 cm, 72 kg |
| 42 | `"zico"` | ジーコ | Brazil (54) | OM | right | 173 cm, 71 kg |
| 43 | `"rivelino"` | リベリーノ | Brazil (54) | OM | left | 169 cm, 73 kg |
| 44 | `"ardiles"`, `"osvaldo ardiles"` | アルディレス, オズバルド アルディレス | Argentina (59) | OM | left | 169 cm, 62 kg |
| 45 | `"hagi"`, `"gheorghe hagi"` | ハジ, ゲオルゲ ハジ | Romania (40) | OM | left | 174 cm, 73 kg |
| 46 | `"breitner"`, `"paul breitner"` | ブライトナー, パウル ブライトナー | Germany (3) | OM, LSM, LWB | left | 176 cm, 73 kg |
| 47 | `"gascoigne"`, `"paul gascoigne"` | ガスコイン, ポール ガスコイン | England (1) | OM | right | 178 cm, 74 kg |
| 48 | `"stojkovic"`, `"dragan stojkovic"` | ストイコビッチ, ドラガン ストイコビッチ | Serbia and Montenegro (27) | OM | right | 174 cm, 72 kg |
| 49 | `"scifo"`, `"vincenzo scifo"` | シーフォ, ビンチェンツォ シーフォ | Belgium (9) | OM | left | 175 cm, 70 kg |
| 50 | `"francescoli"`, `"enzo francescoli"` | フランチェスコリ, エンツォ フランチェスコリ | Uruguay (62) | OM, FW | right | 180 cm, 73 kg |
| 51 | `"tigana"`, `"jean tigana"` | ティガナ, ジャン ティガナ | France (2) | RSM, LSM | left | 168 cm, 62 kg |
| 52 | `"giresse"`, `"alain giresse"` | ジレス, アラン ジレス | France (2) | RSM, LSM | left | 162 cm, 62 kg |
| 53 | `"waddle"`, `"chris waddle"` | ワドル, クリス ワドル | England (1) | RSM, LSM | left | 183 cm, 75 kg |
| 54 | `"andrade"`, `"jose andrade"` | アンドラーデ, ホセ アンドラーデ | Uruguay (62) | RSM | right | 179 cm, 77 kg |
| 55 | `"blokhin"`, `"oleg blokhin"` | ブロヒン, オレグ ブロヒン | Ukraine (43) | LWG, FW | right | 180 cm, 72 kg |
| 56 | `"best"`, `"george best"` | ベスト, ジョージ ベスト | Northern Ireland (14) | LWG, RWG, FW | right | 174 cm, 65 kg |
| 57 | `"dzajic"`, `"dragan dzajic"` | ジャイッチ, ドラガン ジャイッチ | Serbia and Montenegro (27) | LWG, FW | left | 174 cm, 77 kg |
| 58 | `"rensenbrink"`, `"rob rensenbrink"` | レンセンブリンク, ロブ レンセンブリンク | Netherlands (6) | LWG, FW | left | 178 cm, 76 kg |
| 59 | `"pele"` | ペレ | Brazil (54) | FW, OM | right | 171 cm, 73 kg |
| 60 | `"maradona"`, `"diego maradona"` | マラドーナ, ディエゴ マラドーナ | Argentina (59) | FW, OM | left | 166 cm, 67 kg |
| 61 | `"muller"`, `"gerd muller"` | ミュラー, ゲルト ミュラー | Germany (3) | FW | right | 175 cm, 77 kg |
| 62 | `"eusebio"` | エウゼビオ | Portugal (15) | FW | right | 175 cm, 76 kg |
| 63 | `"rossi"`, `"paolo rossi"` | ロッシ, パオロ ロッシ | Italy (4) | FW | right | 174 cm, 66 kg |
| 64 | `"kenpes"`, `"mario kenpes"` | ケンペス, マリオ ケンペス | Argentina (59) | FW, OM | right | 181 cm, 78 kg |
| 65 | `"puskas"`, `"ferenc puskas"` | プスカシュ, フェレンツ プスカシュ | Hungary (24) | FW | right | 172 cm, 75 kg |
| 66 | `"baggio"`, `"roberto baggio"` | バッジョ, ロベルト バッジョ, バッジオ | Italy (4) | FW, OM | right | 174 cm, 73 kg |
| 67 | `"batistuta"`, `"gabriel batistuta"` | バティストゥータ, ガブリエル バティストゥータ | Argentina (59) | FW | right | 185 cm, 73 kg |
| 68 | `"klinsmann"`, `"jurgen klinsmann"` | クリンスマン, ユルゲン クリンスマン | Germany (3) | FW | right | 182 cm, 73 kg |
| 69 | `"cantona"`, `"eric cantona"` | カントナ, エリック カントナ | France (2) | FW, OM | right | 188 cm, 88 kg |
| 70 | `"lineker"`, `"gary lineker"` | リネカー, ガリー リネカー | England (1) | FW | right | 177 cm, 74 kg |
| 71 | `"van basten"`, `"marco van basten"` | ファンバステン, マルコ ファンバステン | Netherlands (6) | FW | right | 188 cm, 80 kg |
| 72 | `"voller"`, `"rudi voller"` | フェラー, ルディ フェラー | Germany (3) | FW | right | 177 cm, 71 kg |
| 73 | `"gullit"`, `"ruud gullit"` | フリット, ルート フリット | Netherlands (6) | FW, OM | right | 186 cm, 83 kg |
| 74 | `"garrincha"` | ガリンシャ | Brazil (54) | RWG, FW | right | 169 cm, 72 kg |
| 75 | `"keegan"`, `"kevin keegan"` | キーガン, ケビン キーガン | England (1) | RWG, FW, OM | right | 172 cm, 73 kg |
| 76 | `"matthews"`, `"stanley matthews"` | マシューズ, スタンリー マシューズ | England (1) | RWG, FW | right | 174 cm, 71 kg |
| 77 | `"caniggia"`, `"claudio caniggia"` | カニーヒア, クラウディオ カニーヒア | Argentina (59) | RWG, LWG, FW | right | 175 cm, 67 kg |
| 78 | `"oliver atton"`, `"olivier atton"`, `"oliver hutton "` | オリバー アットン, オリベル アトム | any (0xff) | OM | right | 175 cm, 64 kg |
| 79 | `"benjiamin price"`, `"thomas price"`, `"benji price "` | ベンジャミン プライス, トーマス プライス, ベンジ プライス | any (0xff) | GK | right | 183 cm, 77 kg |
| 80 | `"ed warner"`, `"ed warner "` | エド ワーナー | any (0xff) | GK | right | 185 cm, 74 kg |
| 81 | `"alan crocker"`, `"alan crocker "` | アラン クロッカー | any (0xff) | GK | right | 185 cm, 74 kg |
| 82 | `"teo sellers"` | テオ セラーズ | any (0xff) | GK | right | 185 cm, 74 kg |
| 83 | `"ralph petherson"`, `"ralph peterson"`, `"ralph peterson "` | ラルフ ピーターソン | any (0xff) | LWB, RWB | right | 185 cm, 74 kg |
| 84 | `"julian ross"`, `"julian joss"`, `"julian ross "` | ジュリアン ロス | any (0xff) | CB, OM | right | 177 cm, 64 kg |
| 85 | `"clifford yuma"`, `"clifford yuma "` | クリフォード ユマ | any (0xff) | CB | right | 177 cm, 64 kg |
| 86 | `"bob denver"`, `"bob denver "` | ボブ デンバー | any (0xff) | CB | right | 177 cm, 64 kg |
| 87 | `"philip callaghan"`, `"philip calahan"`, `"philip callaghan "` | フィリップ カラハン | any (0xff) | CB, DM | right | 176 cm, 66 kg |
| 88 | `"jack morris"` | ジャック モリス | any (0xff) | DM | right | 176 cm, 66 kg |
| 89 | `" bruce arper"`, `"bruce harper"`, `"bruce harper "` | ブルース ハーパー | any (0xff) | RWB, LWB | right | 176 cm, 66 kg |
| 90 | `"danny mellow"`, `"danny melo"`, `"danny mallow "` | ダニー メロウ | any (0xff) | OM | right | 176 cm, 66 kg |
| 91 | `"tom becker"`, `"ben becker"`, `"tom becker "` | トム ベッカー, ベン ベッカー | any (0xff) | OM, LSM | right | 174 cm, 62 kg |
| 92 | `"jason derrick"`, `"james derrick "` | ジェイソン デリック | any (0xff) | RSM | right | 167 cm, 60 kg |
| 93 | `"james derrick"`, `"jason derrick "` | ジェームス デリック | any (0xff) | DM, OM | right | 167 cm, 60 kg |
| 94 | `"paul diamond"` | ポール ダイアモンド | any (0xff) | DM | right | 167 cm, 60 kg |
| 95 | `"patrick everet "`, `"patrick everett"`, `"patrick everett "` | パトリック エベレット | any (0xff) | FW | right | 167 cm, 60 kg |
| 96 | `"ted carter"` | テッド カーター | any (0xff) | RWG, FW | right | 167 cm, 60 kg |
| 97 | `"johnny mason "` | ジョニー メイソン | any (0xff) | FW | right | 167 cm, 60 kg |
| 98 | `"mark lenders"`, `"marc landers"`, `"mark lenders "` | マーク レンダース | any (0xff) | FW | right | 180 cm, 70 kg |
| 99 | `"rob denton"` | ロブ デントン | any (0xff) | RSM, OM | right | 180 cm, 70 kg |

## Tested in PCSX2

On a `--mod player-editor,retail-text` disc (Nexxus's report,
2026-12-03): a player named Beckenbauer (row 9) and one named after a
*Captain Tsubasa* legend both became the legend. No other row has been
tried, and no Japanese name.

## Still unknown

- What the third hundred of names (9200–9299) is for
  ([`PLAYER_EDITOR.md`](PLAYER_EDITOR.md#still-unknown)).
- Whether the Japanese names match when typed in the Japanese editor.

## Checking the claims

```bash
python SRC/mbb.py dump DAT/MESSAGE/MES.PAC --cat 2000 --lang 1
python SRC/mbb.py dump DAT_JP/MESSAGE/MES.PAC --cat 2000 --lang 0
python SRC/emblem.py info DAT/EMBLEM
```

The nations, positions, foot, height and weight are table 26's bytes
0–8; the Player editor tab of `editor.py` shows them row by row.
