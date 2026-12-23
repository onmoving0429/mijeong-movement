# 온무빙 · ON MOVING — 웹 예약 사이트

미자리님의 요가·무브먼트 스튜디오 **온무빙(ON MOVING)** 예약 사이트입니다.
피클 앱 없이도 일반 브라우저에서 실시간 예약·신규신청·회원관리·매출관리·시퀀스 열람이 됩니다.

- 배포 주소: https://onmoving0429.github.io/mijeong-movement/
- 데이터베이스: Firebase Cloud Firestore 프로젝트 `on-moving-studio` (무료 Spark 플랜)

## 구성

| 파일 | 설명 |
| --- | --- |
| `index.html` | 사이트 전체 (HTML + CSS + JS, Firebase SDK) |
| `firestore.rules` | Firestore 보안 규칙 (참고용 사본) |

## 프로그램

- **핸드스탠드 무브먼트**: 화 18:00–20:00(남부터미널 오어 댄스 스튜디오, 2027년 1월부터) · 수 14:00–16:00(동탄) · 목 14:00–16:00(여의도) · 토·일 12:00–14:00(여의도) · 정원 8명
  - 정규반(100–120분): 4회 240,000 / 6회 340,000 / 8회 420,000 / 2개월 무제한 750,000원 (횟수 제한 없이 자유롭게 수강)
  - 시퀀스반(60분, 시작 1시간 뒤 입장): 4회 160,000 / 6회 220,000 / 8회 260,000원
  - 모든 핸드스탠드 수강권 유효기간은 2개월(매월 1일 시작 기준 60일)입니다.
  - **정규반 무제한권**: 유효기간 내 횟수 차감 없이, 횟수 제한 없이 자유롭게 수강할 수 있습니다. 환불은 이용 횟수 × 1회 정가(정규반 70,000원) 차감 후 잔여 금액 10% 위약금 공제로 계산합니다.
  - 신규 등록은 매월 월초(1일) 시작만 가능하며, 월 중간 합류는 어렵습니다. (수업은 매월 1–28일 운영, 29–31일 휴강)
- **펑셔널 요가**: 토 10:30–11:30 · 일 10:00–11:00 (요가온스튜디오 여의도)
  - 첫 방문 체험 1회 25,000 (1개월) / 1회권(원데이) 1회 35,000 (1개월) / 4회권 120,000원 (1개월) / 4회 여유권 140,000원 (2개월, 추천)
  - 8회권(200,000원)은 단종되어 판매 목록에서 제외(`LEGACY_PASS_PRODUCTS`)되며, 기존 발급분 표시·환불 계산에만 쓴다.
  - 상시 등록 및 월 중간 합류 가능 · 수강권 시작일은 매월 1–28일 중 토·일 수업일 달력에서 선택(29–31일 휴강)
- 두 프로그램 모두 수업은 매월 1–28일까지만 진행하고 29–31일은 휴강합니다.
- 취소·변경은 수업 시작 1시간 전까지 (이후 취소 버튼이 잠깁니다).
- **2인 미만 예약 시 휴강**: 수업 시작 1시간 전에 예약이 2명 미만이면 자동 휴강(`status: closed`, `close_reason: "2인 미만 휴강 (수업 1시간 전 확정)"`)되며, 1명 예약자는 자동 취소되고 수강권 1회가 복구됩니다. 강사가 직접 연 수업(`manual_open: true`)은 자동 휴강하지 않습니다.

## 회원 화면

- `내 수강권` 탭에서 **이름 + 연락처 뒷자리** 또는 **강사가 발급한 4자리 회원 코드**로 로그인합니다.
- 로그인 폼의 **자동 로그인** 체크(기본 켜짐)를 켜고 로그인하면 이 브라우저에 저장되어 다음 방문에도 자동 로그인되고, 체크를 풀면 탭/브라우저를 닫을 때 로그아웃됩니다.
- 로그인한 상태에서는 상단 **로그아웃** 버튼(또는 `내 수강권` 탭의 로그아웃)으로 저장된 로그인 정보를 지우고 로그아웃할 수 있습니다.
- 유효한 수강권이 있으면 예약 달력이 열립니다. 잔여 횟수가 0이어도 앞으로 예약·대기 중인 수업이 있으면 달력이 열려 본인 예약을 확인·취소할 수 있고(새 예약은 불가), 수강권도 예약도 없으면 신규신청으로 안내합니다.

## 강사 모드

- `안내` 탭 맨 아래의 작은 **강사 모드** 링크 → PIN 입력.
- 기본 PIN: `0909` (강사 모드 → 안내/설정 탭에서 변경 가능)
- 강사 모드 로그인 시 **자동 로그인** 체크(기본 꺼짐)를 켜면 이 브라우저에서 강사 모드가 유지되고, 끄면 탭/브라우저를 닫을 때 풀립니다.
- 로그아웃: 상단 **로그아웃** 버튼(강사 모드 + 회원 로그인 모두 해제) 또는 `안내/설정` 탭의 **강사 모드 로그아웃** 버튼(강사 모드만 해제 후 회원 화면으로 복귀).
- 강사 모드에서: 수업 추가/휴강, 명단·출석, 회원 등록(회원 코드 자동 발급), 회원 정보 수정(이름·연락처·회원코드·메모·수강권 시작일·종료일)·회원 삭제, 수강권 발급/조정/기간 수정·만료·환불·삭제, 신규신청 승인, 매출 기록, 공지·시퀀스 편집, 수업 시간표 자동 생성.

## 수업 시간표 자동 생성

강사 모드로 들어가면 오늘부터 75일치 수업이 자동으로 만들어집니다(이미 있는 수업은 그대로).
`안내/설정` 탭의 **수업 자동 생성** 버튼으로 언제든 다시 채울 수 있습니다. 29–31일은 만들지 않습니다.
화요일 남부터미널 오어 댄스 스튜디오 수업은 2027년 1월 1일부터만 생성합니다.

## 읽기 횟수 절감 (Firestore 무료 Spark 플랜 대응)

- 화면을 새로고침할 때 `classes`(오늘 이후만)·`notice`는 한 번만 읽어 회원/강사 화면이 함께 씁니다.
- 수업 시간표 자동 생성은 `settings/schedule_until_handstand`·`settings/schedule_until_functional`에 마지막 생성일을 기록해, 그 날짜까지 이미 만들어져 있으면 전체 `classes`를 다시 읽지 않습니다. 강사 모드의 **수업 자동 생성** 버튼은 강제로 전체를 다시 확인합니다.
- 2인 미만 자동 휴강 확인은 오늘 날짜 수업만 조회합니다(5분에 한 번).
- `classes` 조회는 지난 날짜를 제외합니다(`date >= 오늘`, 지난 달력·지난 수업 출석은 표시되지 않음).

## Firestore 컬렉션

| 컬렉션 | 문서 ID | 필드 |
| --- | --- | --- |
| `settings` | `notice_handstand` `notice_functional` `admin_pin` `schedule_until_handstand` `schedule_until_functional` | `value` |
| `classes` | `{program}_{YYYY-MM-DD}_{HH:MM}` | program, date, start, end, seq_start, location, title, capacity, status, booked_count, waitlist_count |
| `members` | 자동 | program, name, phone, phone_last4, memo, code, created_at |
| `passes` | 자동 | memberId, program, track, product_id, price, total_count, remaining_count, unlimited(무제한권 여부), starts_at, expires_at, status(active/expired/refunded), refunded_amount, refunded_at, expired_at, created_at |
| `bookings` | `{classId}__{memberId}` | classId, memberId, program, passId, track, status, created_at |
| `applications` | 자동 | program, clientId, name, phone, track, product_id, payment_method, start_month, desired_start_date(펑셔널 요가 희망 시작일), group_chat_invite(단톡방 초대 여부), experience, status, created_at |
| `sales` | 자동 | program, sale_date, member_name, title, amount, payment_method, memo, created_at |
| `sequences` | 자동 | program, level, title, content, updated_at |

## 주의

- Firestore 규칙이 공개 읽기·쓰기입니다. 강사 기능은 앱 안의 PIN으로만 막혀 있으므로,
  회원 이름·연락처가 공개 데이터베이스에 저장된다는 점을 감안해 운영해 주세요.
  (필요하면 Firebase Authentication + 규칙 강화로 바꿀 수 있습니다.)
