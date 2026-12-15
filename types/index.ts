/** 상세 페이지 하단 갤러리 한 장. 캡션은 이미지 아래 작은 글씨로 나온다. */
export interface ProjectImage {
  src: string;
  caption?: string;
}

export interface ProjectLinks {
  github?: string;
  demo?: string;
  paper?: string;
}

export interface Project {
  id: number;          // 고유 id (admin이 Date.now()로 생성). 화면의 번호는 배열 순서에서 파생한다.
  slug: string;        // URL slug (/projects/[slug])
  title: string;
  subtitle: string;    // 한 줄 설명
  role?: string;
  recognition?: string[]; // 프로젝트/기업의 선정 이력
  year: number;
  category: string[];  // ['Medical AI', 'Vision', ...]
  stack: string[];
  description: string; // 일반 텍스트. 줄바꿈은 유지되지만 마크다운은 렌더되지 않는다
  thumbnail: string;   // /uploads/... 또는 영상 URL
  thumbnailPoster?: string; // 영상 로딩/모션 축소 시 표시할 이미지
  mediaCaption?: string;
  images: ProjectImage[];
  links: ProjectLinks;
  featured: boolean;   // 현재 화면에 쓰이지 않는다(admin 저장 시 보존)
  lab?: boolean;       // true면 홈 Projects가 아니라 /lab(개인 도구·실험)에 나온다
  relatedPapers?: string[]; // 이 연구에서 나온 논문의 papers.json slug. 상세에 Publications로, 논문 상세에 Project로 나온다
  relatedPosts?: string[];  // 관련 글의 posts.json slug. 상세에 Writing으로, 글 상세에 Part of로 나온다
}

/** 게재 상태. 'published'가 기본이고, 나머지는 목록에서 따로 묶인다. */
/** in-press = 심사를 통과해 게재가 확정됐지만 아직 온라인에 나오지 않은 논문. 동료평가 실적으로 센다. */
export type PaperStatus = 'published' | 'in-press' | 'preprint' | 'under-review';
/** 저자 기여. 화면에는 한국어 배지로 나온다(components/PublicationsSection.tsx). */
export type AuthorRole = 'first' | 'co-first' | 'contributing';

export interface Paper {
  id: number;
  slug: string;        // URL slug (/papers/[slug])
  title: string;
  titleKo?: string;    // 국문 병기 (선택)
  authors: string;     // 한 줄 문자열. 심사 중 원고는 비워 둘 수 있다
  journal: string;     // 학술지 또는 투고처
  year: number;
  status?: PaperStatus;  // 없으면 published
  role?: AuthorRole;
  note?: string;       // 권·호·쪽, 투고일 등 보조 표기
  abstract?: string;   // 핵심 결과
  links: { arxiv?: string; pdf?: string; doi?: string };
}

export interface AwardMetric {
  label: string;
  value: string;
  note?: string;
}

export interface Award {
  id: number;
  title: string;       // 과제명
  titleEn?: string;
  event: string;       // 대회명
  organizer?: string;  // 주최 / 주관
  year: number;
  prize: string;       // 상격
  role?: string;       // 본인 역할
  team?: string;
  description?: string;
  metrics?: AwardMetric[];
}

export interface ResearchItem {
  id: number;
  title: string;
  description: string;
  status: 'ongoing' | 'completed';
  tags: string[];
}

export interface Piece {
  id: number;
  slug: string;
  title?: string | null;
  date: string;        // "2025-03"
  image: string;       // 이미지 또는 영상(mp4/webm/mov) URL
  prompt: string;      // AI prompt or description
  featured?: boolean;  // true면 hero "Selected work"에 노출
}

export interface Post {
  id: number;
  slug: string;
  title: string;
  date: string;        // "2026-04-16"
  summary: string;     // one-line preview shown in list
  content: string;     // full body text (plain / newline-separated)
  tags: string[];
  cover?: string;      // 대표 이미지. 있으면 hero "Selected work"에 노출
}

export interface ProfileLink {
  label: string;       // "GitHub"
  handle: string;      // 화면에 보이는 짧은 표기 "minyoungci"
  href: string;
}

export interface Profile {
  name: string;          // "Minyoung KIM"
  nameLines: string[];   // hero 표기 ["Minyoung", "Kim"]
  nameKo?: string;
  tagline: string;       // "Medical AI / Futurist"
  identity: string;      // 한 줄 정체성 (국문)
  identityEn?: string;   // 영문 보조 문장
  position?: string;     // 학위 과정 등 현재 자리. hero 자격 줄에서 affiliation 앞에 붙는다
  affiliation?: string;
  location?: string;
  email: string;
  bio: string[];         // 문단 배열 (국문)
  bioEn?: string[];      // 영문 bio. /about에만 표시
  contactTitle?: string; // Contact 섹션 큰 글자
  contactLine?: string;  // Contact 섹션 한 줄
  links: ProfileLink[];
}

export type TimelineKind = 'career' | 'education' | 'grant' | 'award' | 'scholarship' | 'activity';

export interface TimelineEntry {
  year: string;          // "2024–", "2022–2024"
  title: string;
  org?: string;
  description?: string;
  kind: TimelineKind;
}
