# factdrift report: circuscompany public pages

Checked 11 pages on 05 Dec 2026. Extractors: rules + Claude (11 of 11 pages).

**6 findings**: 5 contradictions, 1 to review (a condition may explain them).

> Facts in use from config/example_owner_decisions.toml: where a fact is set, each finding is a page that contradicts it. Drafted fixes need the owner's approval.

## 1. QUIGA free games: 3 place(s) contradict the confirmed fact (7-day free trial)

*Contradiction* · *both sides on the same page*

| Says | Where | Quote (in context) | Condition | Found by |
|---|---|---|---|---|
| no trial | https://games.quiga.io/en | …ingle-player. Family and friends can take turns on the same device. Frequently asked questions Is Quiga free? **Every playable game on quiga.io is free, with no payment, subscription or trial period.** The QuigaPlay app has separate payment rules. What ages is Quiga for? For Every Age, 5 to 75+ Does Quiga work… |  | claude |
| no trial | https://games.quiga.io/es | … jugador. Familiares y amigos pueden turnarse en el mismo dispositivo. Preguntas frecuentes ¿Quiga es gratis? **Los juegos disponibles en quiga.io son gratis, sin pagos, suscripciones ni pruebas.** La aplicación QuigaPlay es independiente. ¿Para qué edades es Quiga? Para todas las edades, de 5 a más de 75 … |  | rules+claude |
| no trial | https://games.quiga.io/ja | …ァミリーに最大 5 人 1 つのファミリーには最大 5 人が入り、それぞれ別のプロフィールを持ちます。 現在のウェブゲームは1人用です。家族や友人と同じ端末で交代して遊べます。 よくある質問 Quiga は無料ですか？ **quiga.ioで遊べるゲームは無料で、支払い・定期購入・体験期間はありません。**QuigaPlayアプリは別です。 Quiga は何歳向けですか？ 5歳から75歳以上まで Quiga はスマートフォンでも使えますか？ はい。Quiga はスマートフォン・タブレット・パソコンの最新のブラウザで動き、ア… |  | claude |
| 7-day free trial | https://games.quiga.io/es | …os Descubre Quiga \| Juegos Juega con tu pensamiento. Reta a tu familia. Diviértete. 🎉 ¡Quiga ya está abierto! **Inicia sesión y juega 7 días gratis.** Todos Elegir Según tu momento Popular ahora De camino Aburrimiento Fin de semana Descanso Con energía Antiest… | Appears in a launch announcement banner; the FAQ on the same page says there is no trial. | rules+claude |
| 7-day free trial | https://games.quiga.io/ja | …a デイリー リーダーボード フレンド JA JA ホーム デイリー リーダーボード フレンド もっと見る ゲーム 発見 クイガ \| ゲーム 思考力ゲームで遊んで、家族で挑んで、一緒に楽しもう。 🎉 Quigaオープン！**ログインで7日間無料** — まずは遊んでみよう！ すべて 選ぶ こんな気分のとき いま人気 移動中に ひまつぶし 週末に 休憩中 ワクワク ストレス解消 頭の体操 集中力 論理力 数学 記憶力 パターン認識 空間認識 反射神経 戦略 誰と遊ぶ… | Appears in a launch announcement banner; the FAQ on the same page says there is no trial. | rules+claude |

**Drafted fixes** (for the owner to approve):

- https://games.quiga.io/en: "Every playable game on quiga.io is free, with no payment, subscription or trial period." → "Every playable game on quiga.io is free to try with a 7-day free trial period." (Every playable game on quiga.io is free to try with a 7-day free trial period.)
- https://games.quiga.io/es: "Los juegos disponibles en quiga.io son gratis, sin pagos, suscripciones ni pruebas." → "Los juegos disponibles en quiga.io se pueden probar gratis con una prueba de 7 días." (The games available on quiga.io can be tried for free with a 7-day trial.)
- https://games.quiga.io/ja: "quiga.ioで遊べるゲームは無料で、支払い・定期購入・体験期間はありません。" → "quiga.ioで遊べるゲームは、7日間の無料体験期間中は無料で遊べます。" (Games playable on quiga.io are free to play during the 7-day free trial period.)

## 2. QUIGA 128 (MBTI): 3 page(s) declare the wrong language to browsers and screen readers

*Contradiction*

https://mbti.quiga.io/en says lang="ko", https://mbti.quiga.io/ja says lang="ko", https://mbti.quiga.io/ar says lang="ko". Arabic pages also need dir="rtl".

## 3. WAGZAK JUMP: pages disagree on ads (no ads vs has ads)

*Contradiction* · *both sides on the same page*

| Says | Where | Quote (in context) | Condition | Found by |
|---|---|---|---|---|
| no ads | https://membership.wagzak.io/en | …ing with my classmates $ 151 / 12 months $0.42/student/mo. Each child, own pace, own path Teacher's Dashboard **Ad-free learning time** Get Started Cake 50 people Bigger, Bolder Learning Together $ 198 / 12 months $0.33/student/mo. All Candy Val… | Listed as a feature of the school group plans, which do not name a product. | claude |
| no ads | https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=en | …n, AR animal, story and sticker board in one pass • No extra charges Safe environment — no worry, just play • **No ads with the JUMP Pass** • No inappropriate content, a safe digital space • A space parents can trust Six JUMPs that grow through ques… | Only with a purchased JUMP Pass. | rules+claude |
| no ads | https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=ko | …기심이 습관으로 합리적인 가치 — 한 권의 문제집이 열어주는 1년 • 문제집 한 권 값으로, 모든 레슨·AR 동물·동화·스티커판까지 • 추가 결제 없음 안전한 환경 — 기다림 제로, 걱정 제로 • **JUMP 이용권이면 광고 없음** • 부적절한 콘텐츠 없는, 안전한 디지털 공간 • 아이가 스스로 흥미를 갖고, 안전하게 정답보다 질문으로 성장하는 6가지 JUMP WhyWhy — 찾고, 눌러 보고, 쓰임새까지 알아봐요 아이의 '… | Only with a purchased JUMP Pass. | rules+claude |
| no ads | https://wagzak.io/en/jump | …GZAK RUN Download the app WAGZAK Marker Coloring PDF WAGZAK JUMP Download the app 100+ Content 30 Languages 0 **No Ads** Here's what play looks like in the app Touch it in 3D, then bring it right in front of you with AR. 1 Touch a… |  | rules+claude |
| no ads | https://wagzak.io/en/jump | …ts Growth 6 mo · $7.77 ($1.30/mo) 57% off Teacher-designed curriculum Spark growth within Daily Growth Habits **Ad-free, safe learning** Great education doesn't have to be expensive New content monthly Cheer Cards: Connecting kids and parents 51 … |  | rules+claude |
| no ads | https://wagzak.io/llms.txt | …놀이 앱 WAGZAK RUN(와그작 런), 설치 없이 브라우저에서 하는 퀴즈·생각 게임 Quiga, 종이와 연필로 하는 아날로그 학습 ZemiNa를 운영합니다. 홈페이지는 51개 언어로 열립니다. **WAGZAK JUMP는 광고 없이 운영되며** 7일 무료 체험을 제공합니다. Quiga는 설치 없이 브라우저에서 바로 플레이합니다. 증강현실 색칠놀이 마커(도안 PDF 23장)와 ZemiNa 활동지는 회원 가입이나 결제 없이 무료로 내려받을 … |  | rules+claude |
| no ads | https://wagzak.io/llms.txt | …비스 구역 - [와그작 홈](https://wagzak.io/): 브랜드 홈 — 서비스·캐릭터·이용권 안내 - [와그작 점프 (WAGZAK JUMP)](https://wagzak.io/jump): **3D·AR 놀이학습 앱. 광고 없음**, 7일 무료 체험. iOS·Android - [와그작 런 (WAGZAK RUN)](https://run.wagzak.io/): 무료 증강현실 색칠놀이·마커 앱. 마법 종이를 인쇄해 앱으로 비추면 … |  | claude |
| no ads | https://wagzak.io/llms.txt | …run.wagzak.io/zh-TW/)：免費的擴增實境著色 App。列印魔法紙並著色後，用 App 掃描，畫作就會活起來。 - [WAGZAK JUMP](https://wagzak.io/zh-TW/jump)：**以 3D 與 AR 邊玩邊學的 App，無廣告**，提供 7 天免費試用，適用於 iOS 和 Android。 - [Quiga](https://wagzak.io/zh-TW/play)：適合全家一起玩的問答與思考遊戲，無須安裝，即可直接在瀏覽器中遊玩。 - [Ze… |  | claude |
| no ads | https://wagzak.io/llms.txt | …**WAGZAK RUN 是什麼？** WAGZAK RUN 是一款免費的擴增實境著色 App。下載並列印魔法紙、完成著色後，用 App 掃描，畫作就會以擴增實境活起來。 - **WAGZAK JUMP 有廣告嗎？** **WAGZAK JUMP 沒有廣告**，並提供 7 天免費試用。 - **Quiga 需要安裝嗎？** 不需要，可以直接在瀏覽器中遊玩。 - **支援多少種語言？** 本網站提供 51 種語言，包括繁體中文（台灣）。 ### 營運資訊 - 營運公司：韓國公司… |  | claude |
| has ads | https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=en | …Settings Privacy Policy • Terms of Service Games Apps Books Kids WAGZAK JUMP: Kids Play & Learn circuscompany **Contains ads** In-app purchases Rated for 3+ info 1K+ Downloads Install Share Add to wishlist Rated for 3+ Learn more About … | This is a Google Play store-generated badge, not text written by the developer. | rules+claude |
| has ads | https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=ko | …_other 기기 구매 Play Pass Play 맞춤설정 settings 설정 개인정보처리방침 • 서비스 약관 게임 앱 도서 키즈 WAGZAK JUMP: 어린이 놀이학습 circuscompany **광고 포함** 인앱 구매 만 3세 이상 info 1천+ 다운로드 설치 공유 위시리스트에 추가 만 3세 이상 자세히 알아보기 앱 정보 arrow_forward "왜?" 라는 질문이 시작되면, 아이는 이미 배우고 … | This is a Google Play store-generated badge, not text written by the developer. | rules+claude |

## 4. WAGZAK JUMP: 7 place(s) contradict the confirmed fact (51 languages)

*Contradiction* · *both sides on the same page*

| Says | Where | Quote (in context) | Condition | Found by |
|---|---|---|---|---|
| 30 languages | https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=en | …rrow_forward When "why?" begins, learning has already started. Kids don't memorize. They jump into questions. **STEAM play made with teachers' input, in 30 languages.** Six worlds where kids grow their own answers. The WAGZAK JUMP Promise Made with teachers — play that makes se… |  | rules+claude |
| 30 languages | https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=en | …es, aim and score. • Focus and timing • Short, fun, and always "one more!" Story — Aesop's fables, read aloud **Aesop picture books, read aloud with music in 30 languages.** • Stories kids want to hear again and again • A "why?" to talk about in every fable Stickers — collect, learn… | Only the Story feature (Aesop picture books). | claude |
| 30 languages | https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=en | …n the Lucky Roulette with Star Candy. • Tap an empty '?' slot to hear a hint • Find the hidden WAGZAK friends **30 Languages Worldwide** Lessons and stories are read aloud in 30 languages, and the app's menus speak your child's language. A founda… | Only the read-aloud narration of lessons and stories. | claude |
| 30 languages | https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=ko | …세 이상 자세히 알아보기 앱 정보 arrow_forward "왜?" 라는 질문이 시작되면, 아이는 이미 배우고 있습니다. 정답을 외우지 않습니다. 질문으로 뛰어듭니다. 선생님들의 의견을 담아 만든 **STEAM 놀이학습. 30개국 언어로,** 아이가 "한 번 더!" 를 외치는 6가지 세계에서 자신만의 대답을 길러냅니다. 와그작 점프의 약속 선생님과 함께 — 교실에서도 통하는 놀이 • 현장 선생님들의 의견을 담아 기획 • 교과와 연결된 … | The Korean says languages of 30 countries, read here as 30 languages. | claude |
| 30 languages | https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=ko | …고, 골인! 점프 슛과 점프킥: 장애물을 피하고, 조준하고, 골을 넣는 스포츠 미니게임. • 집중력과 타이밍 • 짧고 신나게, 언제나 "한 번 더!" 스토리 (Story) — 읽어 주는 이솝 우화 **음악과 함께 30개국 언어로 읽어 주는 이솝 우화 그림책.** • 듣고 또 듣고 싶은 이야기 • 우화마다 함께 이야기 나눌 "왜?" 스티커 (Sticker) — 모으고, 배우고, 자랑하고 500개가 넘는 스티커를 모아요: 세계의 친구들, 공룡과 친구들, 그리… | Only the Story feature (Aesop picture books).; The Korean says languages of 30 countries, read here as 30 languages. | claude |
| 30 languages | https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=ko | …나라 음식을 만드는 방법까지. 레슨·미션·레벨업으로 스티커를 모으고, 별 사탕으로 행운의 룰렛을 돌려요. • 빈칸 '?'를 누르면 힌트 소리가 나와요 • 숨어 있는 WAGZAK 친구들을 찾아보세요 **30개국 언어 지원** 레슨과 동화를 30개국 언어로 읽어 주고, 앱 메뉴도 아이의 언어로 만나요. 글로벌 감각을 키워 미래 인재로 성장할 밑거름을 다집니다. 학교에서 만나는 와그작 점프 학교 라이선스 — 교실에서 피어… | Only the read-aloud narration of lessons and stories.; The Korean says languages of 30 countries, read here as 30 languages. | claude |
| 30 languages | https://wagzak.io/en/jump | … come alive. WAGZAK RUN Download the app WAGZAK Marker Coloring PDF WAGZAK JUMP Download the app 100+ Content **30 Languages** 0 No Ads Here's what play looks like in the app Touch it in 3D, then bring it right in front of you with AR. … | Number and label are on separate lines of an in-page stats block. | rules+claude |
| 51 languages | https://wagzak.io/en/jump | …ing Great education doesn't have to be expensive New content monthly Cheer Cards: Connecting kids and parents **51 languages, worldwide** World-renowned K-Education The joy of self-directed learning Raising children who ask questions, not just fin… |  | rules+claude |
| 51 languages | https://wagzak.io/en/jump | …★★★★ Classes changed. AR solar system wowed kids! "Can I touch Jupiter?" Ms. Kim, elementary teacher Jan 2026 **51 Multilingual Support** ★★★★★ Finally, guilt-free screen time! No ads, no junk. My 6-year-old actually asks questions about dinosaurs… | Number and label are on separate lines of a stat placed among customer reviews. | claude |

**Drafted fixes** (for the owner to approve):

- https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=en: "STEAM play made with teachers' input, in 30 languages." → "STEAM play made with teachers' input, in 51 languages." (STEAM play made with teachers' input, in 51 languages.)
- https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=ko: "STEAM 놀이학습. 30개국 언어로," → "STEAM 놀이학습. 51개국 언어로," (STEAM play learning. In 51 languages,)
- https://wagzak.io/en/jump: "30 Languages" → "51 Languages" (51 Languages)

## 5. WAGZAK JUMP: pages disagree on renewal (starts or renews automatically vs does not renew automatically)

*Contradiction*

| Says | Where | Quote (in context) | Condition | Found by |
|---|---|---|---|---|
| starts or renews automatically | https://wagzak.io/en/jump | …Today Unlock all JUMP features right now! Day 5 You'll receive a reminder that the trial is ending soon Day 7 **Your subscription begins. Cancel anytime up to 24 hours before** Where the first "Why?" begins Trusted content made with practicing teachers Grow with the WAGZAK Family Downl… |  | claude |
| does not renew automatically | https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=en | …ashboard to manage classes and content JUMP Pass • 1 month, 6 months, 1 year — choose the duration you need • **No auto-renewal. You decide.** • Expires automatically; purchase again when you're ready. • Try all features free for 7 days before purchase… |  | rules+claude |
| does not renew automatically | https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=ko | … 코드나 QR 코드로 학생이 바로 참여 • 학급 규모에 맞춘 학교 플랜 • 웹 대시보드에서 학급과 콘텐츠 관리 JUMP 이용권 안내 • 방학 1개월, 학기 6개월, 1년 여정 — 필요한 기간만 • **자동 갱신 없이, 부모가 결정합니다** • 기간 만료 시 자동 해지, 다음 기간 원하실 때 재구매 • 모든 기능 7일 무료로 먼저 경험하세요 고객지원 & 제휴문의 • 이메일: hi@wagzak.io • 인스타그램: wagzak_offi… |  | rules+claude |

## 6. QUIGA free games: pages disagree on ads (no ads vs has ads)

*Review* · *both sides on the same page*

At least one side carries a condition. The pages may both be true, but none of them explains when.

| Says | Where | Quote (in context) | Condition | Found by |
|---|---|---|---|---|
| no ads | https://games.quiga.io/en | …ent may appear in a separate area below the game screen. It never covers the game and never interrupts play — **there are no video ads before or during a game, and no sponsored placements inside a game**. Advertising is what keeps every game free. Are there extra charges or in-game purchases on quiga.io? No. Pla… | Only before or during a round and inside the game itself; a banner ad below the game screen is still shown. | claude |
| no ads | https://games.quiga.io/es | … anuncio en un espacio aparte, debajo de la pantalla del juego. Nunca tapa el juego ni interrumpe la partida: **no hay anuncios de vídeo antes ni durante el juego, ni espacios patrocinados dentro de él**. La publicidad es lo que mantiene gratis cada juego. ¿Hay cargos adicionales o compras dentro de los juegos e… | Only before or during a round and inside the game itself; a banner ad below the game screen is still shown. | claude |
| no ads | https://games.quiga.io/ja | …ムは1人用です。家族や友人と同じ端末で交代して遊べます。 quiga.io のゲームには広告が出ますか？ はい。ゲーム画面の下の別枠に広告が表示されることがあります。ゲームを覆うことも、プレイを中断することもありません。**ゲームの前や途中に動画広告はなく、ゲームの中に広告が紛れ込むこともありません。**この広告があるから、すべてのゲームが無料のままでいられます。 quiga.io に追加料金やゲーム内課金はありますか？ いいえ。quiga.io で遊ぶのにアプリ内課金も有料アイテムもガチャもありません。ゲーム内コインは… | Only before or during a round and inside the game itself; a banner ad below the game screen is still shown. | claude |
| has ads | https://games.quiga.io/en | …from a phone to a tablet to a desktop. The choice is yours and you can make it after you have already played. **One advertisement below the game screen** Advertising is how every game here stays free. It appears in one separate area below the game screen, set apa… |  | claude |
| has ads | https://games.quiga.io/en | …s are single-player. Family and friends can take turns on the same device. Do the games on quiga.io show ads? **Yes. An advertisement may appear in a separate area below the game screen.** It never covers the game and never interrupts play — there are no video ads before or during a game, and no s… |  | claude |
| has ads | https://games.quiga.io/es | … acompaña del móvil a la tableta y al ordenador. La decisión es tuya y puedes tomarla cuando ya hayas jugado. **Un anuncio debajo de la pantalla del juego** La publicidad es lo que mantiene gratis cada juego de aquí. Aparece en un único espacio aparte, debajo de la … |  | claude |
| has ads | https://games.quiga.io/es | …ador. Familiares y amigos pueden turnarse en el mismo dispositivo. ¿Los juegos de quiga.io muestran anuncios? **Sí. Puede aparecer un anuncio en un espacio aparte, debajo de la pantalla del juego.** Nunca tapa el juego ni interrumpe la partida: no hay anuncios de vídeo antes ni durante el juego, ni espacios… |  | claude |
| has ads | https://games.quiga.io/ja | …に移ったりすると最初からになります。ログインすればスコアや連続記録、ゲームの成績がアカウントに残り、同じ記録がスマートフォンからタブレット、パソコンへとついてきます。決めるのはあなたで、遊んだ後から決めても構いません。 **ゲーム画面の下に広告が 1 つ** 広告があるから、ここのゲームはすべて無料でいられます。広告はゲーム画面の下の一つの枠だけに出て、タップがずれても当たらないようプレイ領域から離してあります。ゲームを覆うことも、ラウンドの前や途中で再生されることも、ゲー… |  | claude |
| has ads | https://games.quiga.io/ja | …語は自動で判別され、言語メニューからいつでも切り替えられます。 家族や友だちと一緒に遊べますか？ 現在のウェブゲームは1人用です。家族や友人と同じ端末で交代して遊べます。 quiga.io のゲームには広告が出ますか？ **はい。ゲーム画面の下の別枠に広告が表示されることがあります。**ゲームを覆うことも、プレイを中断することもありません。ゲームの前や途中に動画広告はなく、ゲームの中に広告が紛れ込むこともありません。この広告があるから、すべてのゲームが無料のままでいられます。 quiga.io に追加料… |  | claude |

## Rules vs Claude

Claims found by both: 29. Rules only: 0. Claude only: 20.

- Claude only: no ads on https://games.quiga.io/en
- Claude only: has ads on https://games.quiga.io/en
- Claude only: does not renew automatically on https://games.quiga.io/en
- Claude only: no trial on https://games.quiga.io/en
- Claude only: no ads on https://games.quiga.io/es
- Claude only: has ads on https://games.quiga.io/es
- Claude only: does not renew automatically on https://games.quiga.io/es
- Claude only: no ads on https://games.quiga.io/ja
- Claude only: has ads on https://games.quiga.io/ja
- Claude only: does not renew automatically on https://games.quiga.io/ja
- Claude only: no trial on https://games.quiga.io/ja
- Claude only: no ads on https://mbti.quiga.io/ar
- Claude only: has ads on https://mbti.quiga.io/ar
- Claude only: 51 languages on https://mbti.quiga.io/ar
- Claude only: no ads on https://mbti.quiga.io/en
- Claude only: has ads on https://mbti.quiga.io/en
- Claude only: no ads on https://mbti.quiga.io/ja
- Claude only: has ads on https://mbti.quiga.io/ja
- Claude only: 30 languages on https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=ko
- Claude only: starts or renews automatically on https://wagzak.io/en/jump

## Set aside: claims about something else

Claude judged these to be about the whole site, a bundle or another product, so they are not compared with the product's own claims. 6 of the 20 were also matched by the rules, which on their own would have counted them against the product.

- 51 languages, site_or_brand: "홈페이지는 51개 언어로 열립니다" on https://wagzak.io/llms.txt (About the WAGZAK website, not the JUMP app.) [rules+claude]
- 51 languages, site_or_brand: "자주 묻는 질문 36개. 51개 언어" on https://wagzak.io/llms.txt (About the WAGZAK help center.) [claude]
- 51 languages, site_or_brand: "요루바어 (51개)" on https://wagzak.io/llms.txt (List of supported languages in the operator section, about WAGZAK in general.) [claude]
- 51 languages, site_or_brand: "本網站提供 51 種語言" on https://wagzak.io/llms.txt (About the WAGZAK website.) [claude]
- 7-day free trial, site_or_brand: "7-day free trial" on https://membership.wagzak.io/en (Site-wide header button on the WAGZAK membership page.) [rules+claude]
- 7-day free trial, site_or_brand: "Free 7-day" on https://membership.wagzak.io/en (Shown with the WAGZAK Child Pass plans, which cover JUMP, ALL and Play passes.) [claude]
- 7-day free trial, site_or_brand: "7-day trial" on https://membership.wagzak.io/en (Generic checkout panel on the membership page.) [claude]
- no ads, site_or_brand: "Ad-free, safe learning: no harmful content." on https://membership.wagzak.io/en (Listed as a WAGZAK Member Perk.) [rules+claude]
- no ads, site_or_brand: "Ad & Harmful Content: ZERO" on https://membership.wagzak.io/en [claude]
- no ads, site_or_brand: "0 Ad-Free" on https://membership.wagzak.io/en (Number and label are on separate lines in the Child Pass panel.) [claude]
- no ads, other_product: "Safe, ad-free play" on https://membership.wagzak.io/en (Feature of the WAGZAK Play pass.) [claude]
- no ads, site_or_brand: "safe, ad-free curriculum" on https://membership.wagzak.io/en [claude]
- 30 languages, site_or_brand: "30 languages, worldwide" on https://membership.wagzak.io/en (Listed as a WAGZAK Member Perk.) [rules+claude]
- 30 languages, site_or_brand: "Supports 30 languages, letting kids learn in their native language globally." on https://membership.wagzak.io/en (FAQ answer on the membership page; the list that follows names 29 languages.) [claude]
- 51 languages, site_or_brand: "51 Lang. Support" on https://membership.wagzak.io/en (Number and label are on separate lines of a membership stats block.) [claude]
- 51 languages, site_or_brand: "51 Languages" on https://membership.wagzak.io/en (Number and label are on separate lines in the Child Pass panel.) [rules+claude]
- starts or renews automatically, site_or_brand: "your paid plan starts automatically when the trial ends" on https://membership.wagzak.io/en [rules+claude]
- no ads, other_product: "The games on quiga.io do not carry ads." on https://mbti.quiga.io/en [claude]
- no ads, other_product: "The games on quiga.io do not carry ads." on https://mbti.quiga.io/ja [claude]
- no ads, other_product: "The games on quiga.io do not carry ads." on https://mbti.quiga.io/ar [claude]

## Pages checked

- https://wagzak.io/en/jump (web, en, HTTP 200)
- https://wagzak.io/llms.txt (llms.txt, ko, HTTP 200)
- https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=en (store, en, HTTP 200)
- https://play.google.com/store/apps/details?id=com.wagzak.jump&hl=ko (store, ko, HTTP 200)
- https://membership.wagzak.io/en (web, en, HTTP 200)
- https://games.quiga.io/es (web, es, HTTP 200)
- https://games.quiga.io/en (web, en, HTTP 200)
- https://games.quiga.io/ja (web, ja, HTTP 200)
- https://mbti.quiga.io/en (web, en, HTTP 200)
- https://mbti.quiga.io/ja (web, ja, HTTP 200)
- https://mbti.quiga.io/ar (web, ar, HTTP 200)
