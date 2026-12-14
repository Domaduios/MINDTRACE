import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require(path.join(process.env.TEMP || "/tmp", "pw", "node_modules", "playwright-core"));

const EDGE_PATH = "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe";

function imgDataUri(relPath) {
  const abs = path.resolve(relPath);
  const ext = path.extname(abs).toLowerCase();
  const mime = ext === ".svg" ? "image/svg+xml" : ext === ".jpg" || ext === ".jpeg" ? "image/jpeg" : "image/png";
  const b64 = fs.readFileSync(abs).toString("base64");
  return `data:${mime};base64,${b64}`;
}

const html = `<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <title>شرح مشروع MINDTRACE</title>
  <style>
    @page {
      size: A4;
      margin: 20mm 16mm 20mm 16mm;
      @top-left { content: "MINDTRACE — الدليل العلمي والتقني الشامل"; font-size: 9px; color: #64748b; font-family: "Segoe UI", Tahoma, Arial, sans-serif; }
      @bottom-center { content: "صفحة " counter(page) " من " counter(pages); font-size: 9px; color: #64748b; font-family: "Segoe UI", Tahoma, Arial, sans-serif; }
    }
    @page :first { @top-left { content: none; } @bottom-center { content: none; } }
    * { box-sizing: border-box; }
    body {
      font-family: "Segoe UI", "Tahoma", "Arial", sans-serif;
      color: #0f172a;
      line-height: 1.78;
      font-size: 11pt;
      margin: 0;
      padding: 0;
      direction: rtl;
    }
    .cover {
      height: 252mm;
      background: linear-gradient(155deg, #070B18 0%, #0B1224 55%, #101A30 100%);
      color: #f1f5f9;
      padding: 18mm 16mm;
      border-radius: 12px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      page-break-after: always;
      overflow: hidden;
    }
    .cover-badge {
      display: inline-block;
      padding: 6px 14px;
      border-radius: 999px;
      background: rgba(34, 211, 238, 0.14);
      border: 1px solid rgba(34, 211, 238, 0.4);
      color: #22d3ee;
      font-size: 10pt;
      font-weight: 700;
    }
    .cover h1 {
      font-size: 30pt;
      margin: 18px 0 8px;
      color: #ffffff;
      letter-spacing: 0.5px;
    }
    .cover h2 {
      font-size: 15pt;
      font-weight: 600;
      color: #22d3ee;
      margin: 0 0 18px;
    }
    .cover p { color: #cbd5e1; font-size: 11.5pt; }
    .cover-meta {
      border-top: 1px solid #24324b;
      padding-top: 14px;
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
      font-size: 10pt;
      color: #94a3b8;
    }
    .toc { page-break-after: always; }
    .toc h2 { color: #0f172a; border-bottom: 3px solid #2563eb; padding-bottom: 6px; }
    .toc-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 6px 20px;
      font-size: 10pt;
    }
    .toc-item {
      padding: 5px 8px;
      border-bottom: 1px dashed #cbd5e1;
      display: flex;
      justify-content: space-between;
    }
    h2.chapter {
      color: #0f172a;
      background: #f1f5f9;
      border-right: 5px solid #2563eb;
      padding: 8px 12px;
      margin-top: 22px;
      margin-bottom: 10px;
      font-size: 14pt;
      border-radius: 4px;
      page-break-after: avoid;
    }
    h3 { color: #1e3a8a; font-size: 11.5pt; margin-top: 12px; margin-bottom: 6px; page-break-after: avoid; }
    p { margin: 0 0 9px; text-align: justify; }
    ul, ol { margin: 4px 0 10px; padding-right: 22px; }
    li { margin-bottom: 4px; }
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 10px 0 14px;
      font-size: 9.5pt;
      page-break-inside: avoid;
    }
    th {
      background: #0f172a;
      color: #f1f5f9;
      padding: 7px 9px;
      text-align: right;
      border: 1px solid #1e293b;
    }
    td {
      padding: 6px 9px;
      border: 1px solid #cbd5e1;
      vertical-align: top;
    }
    tr:nth-child(even) td { background: #f8fafc; }
    .code {
      direction: ltr;
      text-align: left;
      background: #0f172a;
      color: #e2e8f0;
      padding: 10px 12px;
      border-radius: 6px;
      font-family: Consolas, "Courier New", monospace;
      font-size: 8.8pt;
      overflow-x: auto;
      white-space: pre-wrap;
      margin: 8px 0 12px;
      page-break-inside: avoid;
    }
    .formula {
      direction: ltr;
      text-align: center;
      background: #eff6ff;
      border: 1px solid #bfdbfe;
      color: #1e3a8a;
      padding: 8px 12px;
      border-radius: 6px;
      font-family: "Cambria Math", Consolas, monospace;
      font-size: 10.5pt;
      font-weight: 600;
      margin: 8px 0 12px;
      page-break-inside: avoid;
    }
    .figure {
      margin: 12px 0 16px;
      text-align: center;
      page-break-inside: avoid;
    }
    .figure img {
      max-width: 100%;
      max-height: 112mm;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      box-shadow: 0 2px 8px rgba(15, 23, 42, 0.1);
    }
    .caption {
      font-size: 9pt;
      color: #475569;
      margin-top: 5px;
      font-weight: 600;
    }
    .note {
      background: #fffbeb;
      border-right: 4px solid #f59e0b;
      padding: 8px 12px;
      border-radius: 4px;
      font-size: 10pt;
      margin: 10px 0;
      page-break-inside: avoid;
    }
    .ltr { direction: ltr; unicode-bidi: embed; font-family: Consolas, monospace; font-size: 9.5pt; }
  </style>
</head>
<body>

  <!-- COVER -->
  <section class="cover">
    <div>
      <span class="cover-badge">AI311 — Computational Cognitive Sciences</span>
      <h1>مشروع MINDTRACE</h1>
      <h2>منصة المحاكاة المعرفية الشاملة والذكاء متعدد الوكلاء</h2>
      <p>
        الدليل الهندسي والعلمي الكامل باللغة العربية لشرح المعمارية، النواة المعرفية (9 وحدات)،
        النظام متعدد الوكلاء (10 وكلاء)، الأسس الرياضية، قاعدة البيانات، الذكاء الاصطناعي القابل للتفسير (XAI)،
        والاختبارات الفعلية والنشر الإنتاجي على Vercel وNeon PostgreSQL.
      </p>
    </div>

    <div class="figure" style="margin: 6px 0;">
      <img src="${imgDataUri("docs/assets/screenshots/01_dashboard.png")}" style="border-color:#24324B; max-height:78mm;" />
      <div class="caption" style="color:#94a3b8;">واجهة مرصد MINDTRACE المعرفي بعد إعادة التصميم الكاملة</div>
    </div>

    <div class="cover-meta">
      <div><strong>المستودع:</strong> github.com/Domaduios/MINDTRACE</div>
      <div><strong>الرابط الإنتاجي:</strong> mindtrace-platform-jet.vercel.app</div>
      <div><strong>الفريق:</strong> Domaduios &amp; nnadamagdy</div>
      <div><strong>الإصدار:</strong> 1.0.0 — ديسمبر 2026</div>
    </div>
  </section>

  <!-- TABLE OF CONTENTS -->
  <section class="toc">
    <h2>فهرس المحتويات (30 فصلاً)</h2>
    <div class="toc-grid">
      <div class="toc-item"><span>1. مقدمة عن المشروع</span><span>الفصل 1</span></div>
      <div class="toc-item"><span>2. فكرة المشروع والمشكلة التي يحلها</span><span>الفصل 2</span></div>
      <div class="toc-item"><span>3. أهمية المشروع وتطبيقاته</span><span>الفصل 3</span></div>
      <div class="toc-item"><span>4. أهداف المشروع</span><span>الفصل 4</span></div>
      <div class="toc-item"><span>5. شرح الـ System Architecture</span><span>الفصل 5</span></div>
      <div class="toc-item"><span>6. شرح الـ Backend</span><span>الفصل 6</span></div>
      <div class="toc-item"><span>7. شرح الـ Frontend</span><span>الفصل 7</span></div>
      <div class="toc-item"><span>8. شرح قاعدة البيانات والجداول والعلاقات</span><span>الفصل 8</span></div>
      <div class="toc-item"><span>9. شرح الـ Cognitive Architecture</span><span>الفصل 9</span></div>
      <div class="toc-item"><span>10. شرح كل Cognitive Module بالتفصيل</span><span>الفصل 10</span></div>
      <div class="toc-item"><span>11. شرح الـ 10 Agents وأدوارهم وتفاعلهم</span><span>الفصل 11</span></div>
      <div class="toc-item"><span>12. شرح الـ 10 Application Domains</span><span>الفصل 12</span></div>
      <div class="toc-item"><span>13. شرح خوارزميات اتخاذ القرار والتنسيق</span><span>الفصل 13</span></div>
      <div class="toc-item"><span>14. شرح الأسس الرياضية والمعادلات المستخدمة</span><span>الفصل 14</span></div>
      <div class="toc-item"><span>15. شرح الـ Simulation Lifecycle خطوة بخطوة</span><span>الفصل 15</span></div>
      <div class="toc-item"><span>16. شرح الـ Multi-Agent Orchestration</span><span>الفصل 16</span></div>
      <div class="toc-item"><span>17. شرح الـ Memory وReasoning وPlanning</span><span>الفصل 17</span></div>
      <div class="toc-item"><span>18. شرح Explainable AI (XAI)</span><span>الفصل 18</span></div>
      <div class="toc-item"><span>19. شرح الـ Attention والـ Perception</span><span>الفصل 19</span></div>
      <div class="toc-item"><span>20. شرح الـ Learning and Replanning</span><span>الفصل 20</span></div>
      <div class="toc-item"><span>21. شرح الـ API Endpoints المهمة</span><span>الفصل 21</span></div>
      <div class="toc-item"><span>22. شرح الاختبارات والنتائج الفعلية</span><span>الفصل 22</span></div>
      <div class="toc-item"><span>23. شرح الـ Performance Evaluation</span><span>الفصل 23</span></div>
      <div class="toc-item"><span>24. شرح إعداد وتشغيل المشروع محليًا</span><span>الفصل 24</span></div>
      <div class="toc-item"><span>25. شرح Docker وPostgreSQL وRedis</span><span>الفصل 25</span></div>
      <div class="toc-item"><span>26. شرح الـ Deployment</span><span>الفصل 26</span></div>
      <div class="toc-item"><span>27. شرح كيفية استخدام النظام</span><span>الفصل 27</span></div>
      <div class="toc-item"><span>28. سيناريو عملي كامل لتشغيل Simulation</span><span>الفصل 28</span></div>
      <div class="toc-item"><span>29. المشكلات المحتملة وطريقة حلها</span><span>الفصل 29</span></div>
      <div class="toc-item"><span>30. الخاتمة والمراجع</span><span>الفصل 30</span></div>
    </div>
  </section>

  <!-- CH 1 -->
  <h2 class="chapter">1. مقدمة عن المشروع</h2>
  <p>
    يمثل مشروع <strong>MINDTRACE</strong> (<em>Computational Cognitive Simulation &amp; Multi-Agent Intelligence Platform</em>) منصة بحثية وتعليمية متكاملة في مجال <strong>العلوم المعرفية الحسابية (Computational Cognitive Sciences)</strong>. صُمم النظام لمحاكاة كيفية تفاعل العمليات المعرفية المترابطة — بدءاً من الإدراك والانتباه والذاكرة، مروراً بالاستدلال والتقييم الوجداني الحسابي والتخطيط، ووصولاً إلى اتخاذ القرار والتعلم وما وراء المعرفة (Metacognition) — لإنتاج قرارات قابلة للتفسير والقياس وإعادة الإنتاج.
  </p>

  <!-- CH 2 -->
  <h2 class="chapter">2. فكرة المشروع والمشكلة التي يحلها</h2>
  <p>
    تعاني معظم أنظمة الذكاء الاصطناعي التقليدية (مثل روبوتات المحادثة المعتمدة على النماذج اللغوية فقط) من ثلاث مشكلات رئيسية: <strong>الغموض (Black-Box Opacity)</strong> حيث لا يظهر كيف تحولت المدخلات إلى قرار، و<strong>ضعف قابلية إعادة الإنتاج (Non-Reproducibility)</strong>، و<strong>غياب الترابط المعرفي القابل للاختبار</strong>. يحل MINDTRACE هذه المشكلات عبر بناء نواة معرفية حتمية (Deterministic Cognitive Core) تسجل كل حالة معرفية وسيطة (<span class="ltr">CognitiveSnapshot</span>) وكل رسالة متبادلة بين الوكلاء (<span class="ltr">AgentMessage</span>) في قاعدة بيانات علائقية.
  </p>

  <!-- CH 3 -->
  <h2 class="chapter">3. أهمية المشروع وتطبيقاته</h2>
  <p>
    تبرز أهمية MINDTRACE في قدرته على تحويل المفاهيم النظرية في العلوم المعرفية إلى تجربة معملية تفاعلية قابلة للقياس. يتيح النظام للباحثين والطلاب إجراء دراسات إزالة المكونات (<span class="ltr">Ablation Studies</span>) مثل تعطيل الانتباه أو الذاكرة أو الناقد، ومقارنة أثر ذلك على دقة القرار والمنفعة المتوقعة ومستوى عدم اليقين عبر 10 مجالات تطبيقية مختلفة.
  </p>

  <!-- CH 4 -->
  <h2 class="chapter">4. أهداف المشروع</h2>
  <ul>
    <li>نمذجة <strong>9 وحدات معرفية</strong> مستقلة ومتكاملة تعمل على حالة معرفية موحدة ومُرقّمة (<span class="ltr">CognitiveState</span>).</li>
    <li>تنسيق <strong>10 وكلاء أذكياء</strong> عبر منسق مركزي (<span class="ltr">CognitiveOrchestrator</span>) مع دعم المراجعة النقدية وإعادة التخطيط.</li>
    <li>ضمان <strong>الحتمية وإعادة التشغيل</strong> باستخدام بذور عشوائية ثابتة (<span class="ltr">Random Seeds</span>).</li>
    <li>توفير منصة ويب احترافية تدعم اللغتين <strong>العربية (RTL) والإنجليزية (LTR)</strong> وتصدير تقارير أكاديمية (<span class="ltr">CSV / JSON</span>).</li>
  </ul>

  <!-- CH 5 -->
  <h2 class="chapter">5. شرح الـ System Architecture</h2>
  <p>
    يتبع النظام معمارية ثلاثية الطبقات واضحة الفصل: طبقة العرض التفاعلية (React 18 + TypeScript + Vite)، وطبقة المنطق المعرفي والخدمات الخلفية (FastAPI + Python 3.12)، وطبقة التخزين والاستمرارية (PostgreSQL 16/Neon + Redis 7).
  </p>
  <div class="figure">
    <img src="${imgDataUri("FINAL_DELIVERY/MINDTRACE_Architecture_Diagrams/system_architecture.png")}" />
    <div class="caption">شكل (1): المعمارية العامة للنظام وترابط الواجهة الأمامية والخلفية وقاعدة البيانات</div>
  </div>

  <!-- CH 6 -->
  <h2 class="chapter">6. شرح الـ Backend</h2>
  <p>
    بُني الخادم الخلفي باستخدام إطار العمل <strong>FastAPI</strong> (<span class="ltr">backend/main.py</span>) مع التحقق الصارم من الأنواع عبر <strong>Pydantic v2</strong> (<span class="ltr">backend/schemas/</span>) وإدارة الجلسات عبر <strong>SQLAlchemy 2.0</strong> (<span class="ltr">backend/database/</span>). يشمل الخادم وسيط تحديد معدل الطلبات (<span class="ltr">RateLimitMiddleware</span>) المدعوم بـ Redis أو الذاكرة المحلية، ومعالج استثناءات موحد، وتوثيقاً تلقائياً عبر OpenAPI.
  </p>
  <p>
    <strong>قرار المصادقة (Option B):</strong> بعد تدقيق نظام الحسابات، تبين عدم وجود مزود بريد إلكتروني (SMTP) لتفعيل الحسابات أو استعادة كلمات المرور بشكل حقيقي. وبدلاً من الإبقاء على حسابات وهمية (<span class="ltr">scholar@mindtrace.lab</span>)، تم إزالة نظام المصادقة الوهمي بالكامل وإتاحة المنصة كبوابة بحثية مفتوحة محمية بتحديد معدل الطلبات والتحقق من المدخلات.
  </p>

  <!-- CH 7 -->
  <h2 class="chapter">7. شرح الـ Frontend</h2>
  <p>
    أُعيد تصميم الواجهة الأمامية (<span class="ltr">frontend/src/</span>) بالكامل باستخدام <strong>React 18 + TypeScript + Tailwind CSS</strong>، حيث تم <strong>إزالة الشريط الجانبي (Sidebar) نهائياً</strong> واستبداله بشريط تنقل علوي احترافي (<span class="ltr">Top Navigation Bar</span>) في <span class="ltr">Layout.tsx</span> يضم قوائم منسدلة منظمة، وبحثاً فورياً، وزر تبديل اللغة (EN/AR RTL)، ومؤشر حالة الخادم الحي، مع تغطية كاملة لـ <strong>14 صفحة</strong> متصلة فعلياً بواجهات الـ API.
  </p>
  <div class="figure">
    <img src="${imgDataUri("docs/assets/screenshots/12_arabic_rtl.png")}" />
    <div class="caption">شكل (2): الواجهة العربية الكاملة مع دعم اتجاه RTL في لوحة التحكم الرئيسية</div>
  </div>

  <!-- CH 8 -->
  <h2 class="chapter">8. شرح قاعدة البيانات والجداول والعلاقات</h2>
  <p>
    تتكون قاعدة البيانات العلائقية (المُدارة عبر <strong>Alembic</strong> في <span class="ltr">backend/alembic/</span>) من 23 جدولاً تغطي دورة حياة المحاكاة كاملة: <span class="ltr">scenarios</span>، و<span class="ltr">simulation_runs</span>، و<span class="ltr">simulation_events</span>، و<span class="ltr">cognitive_snapshots</span>، و<span class="ltr">agent_messages</span>، و<span class="ltr">agent_executions</span>، و<span class="ltr">decisions</span>، و<span class="ltr">decision_alternatives</span>، و<span class="ltr">memory_items</span>، و<span class="ltr">memory_associations</span>، و<span class="ltr">experiment_configs</span>، و<span class="ltr">experiment_runs</span>، و<span class="ltr">report_exports</span>.
  </p>
  <div class="figure">
    <img src="${imgDataUri("docs/assets/database_er_diagram.svg")}" />
    <div class="caption">شكل (3): مخطط الكيانات والعلاقات (ER Diagram) لقاعدة بيانات PostgreSQL</div>
  </div>

  <!-- CH 9 -->
  <h2 class="chapter">9. شرح الـ Cognitive Architecture</h2>
  <p>
    تعمل جميع الوحدات المعرفية التسع على بنية بيانات مشتركة موحدة تُسمى <span class="ltr">CognitiveState</span> (<span class="ltr">backend/cognitive/state.py</span>). يضمن هذا التصميم عدم وجود تضارب في البيانات بين المراحل، مع حفظ نسخة مرقمة (<span class="ltr">state_version</span>) بعد كل خطوة لتحقيق التتبع الكامل.
  </p>
  <div class="figure">
    <img src="${imgDataUri("FINAL_DELIVERY/MINDTRACE_Architecture_Diagrams/data_flow_diagram.png")}" />
    <div class="caption">شكل (4): مخطط تدفق البيانات (Data Flow Diagram) عبر الحالة المعرفية المشتركة</div>
  </div>

  <!-- CH 10 -->
  <h2 class="chapter">10. شرح كل Cognitive Module بالتفصيل</h2>
  <table>
    <thead>
      <tr><th>الوحدة المعرفية</th><th>المسار البرمجي</th><th>المسؤولية العلمية</th><th>المخرجات</th></tr>
    </thead>
    <tbody>
      <tr><td>1. الإدراك (Perception)</td><td class="ltr">backend/cognitive/perception.py</td><td>استخراج الميزات، تطبيع القيم، وقياس الغموض</td><td class="ltr">PerceptionResult</td></tr>
      <tr><td>2. الانتباه (Attention)</td><td class="ltr">backend/cognitive/attention.py</td><td>حساب البروز (Salience) وتصفية المشتتات ضمن سعة محدودة</td><td class="ltr">AttentionResult</td></tr>
      <tr><td>3. الذاكرة (Memory)</td><td class="ltr">backend/cognitive/memory.py</td><td>إدارة 5 مخازن ذاكرة واسترجاعها بالارتباط والأهمية</td><td class="ltr">MemoryResult</td></tr>
      <tr><td>4. الاستدلال (Reasoning)</td><td class="ltr">backend/cognitive/reasoning.py</td><td>الاستدلال القاعدي والتحديث البايزي وكشف التناقضات</td><td class="ltr">ReasoningResult</td></tr>
      <tr><td>5. العاطفة والدافعية (Affect)</td><td class="ltr">backend/cognitive/emotion.py</td><td>تجريد حسابي للاستثارة والتكافؤ ونفور المخاطرة</td><td class="ltr">AffectiveState</td></tr>
      <tr><td>6. التخطيط (Planning)</td><td class="ltr">backend/cognitive/planning.py</td><td>توليد الخطط المرشحة وإعادة التخطيط عند التعارض</td><td class="ltr">PlanningResult</td></tr>
      <tr><td>7. اتخاذ القرار (Decision)</td><td class="ltr">backend/cognitive/decision.py</td><td>التقييم متعدد المعايير (MCDA) وتحليل الندم (Regret)</td><td class="ltr">DecisionResult</td></tr>
      <tr><td>8. التعلم (Learning)</td><td class="ltr">backend/cognitive/learning.py</td><td>تحديث المعاملات بناءً على التغذية الراجعة وتسجيل الفارق</td><td class="ltr">LearningResult</td></tr>
      <tr><td>9. ما وراء المعرفة (Metacognition)</td><td class="ltr">backend/cognitive/metacognition.py</td><td>معايرة الثقة، تقدير عدم اليقين المعرفي، ومراقبة الاتساق</td><td class="ltr">MetacognitiveResult</td></tr>
    </tbody>
  </table>

  <!-- CH 11 -->
  <h2 class="chapter">11. شرح الـ 10 Agents وأدوارهم وتفاعلهم</h2>
  <p>
    يتألف النظام متعدد الوكلاء (<span class="ltr">backend/agents/</span>) من 10 وكلاء متخصصين يتواصلون عبر رسائل مهيكلة (<span class="ltr">AgentMessage</span>):
    <strong>PerceptionAgent</strong>، و<strong>AttentionAgent</strong>، و<strong>MemoryAgent</strong>، و<strong>ReasoningAgent</strong>، و<strong>PlanningAgent</strong>، و<strong>SimulationAgent</strong>، و<strong>DecisionAgent</strong>، و<strong>CriticAgent</strong> (لكشف تعارض الميزانية والمخاطر)، و<strong>LearningAgent</strong>، و<strong>CoordinatorAgent</strong> الذي يدير الترتيب والتنسيق.
  </p>
  <div class="figure">
    <img src="${imgDataUri("docs/assets/screenshots/04_agent_network.png")}" />
    <div class="caption">شكل (5): صفحة شبكة الوكلاء التفاعلية (Agent Network) والرسائل المسجلة فعلياً</div>
  </div>

  <!-- CH 12 -->
  <h2 class="chapter">12. شرح الـ 10 Application Domains</h2>
  <p>
    يدعم MINDTRACE عشرة مجالات تطبيقية مسجلة في <span class="ltr">backend/domains/registry.py</span>، لكل منها قوالب سيناريو وقواعد تحقق ومقاييس تقييم خاصة:
  </p>
  <ol>
    <li><strong>السلامة البشرية وتقييم المخاطر</strong> (<span class="ltr">human_safety</span>)</li>
    <li><strong>المحاكاة المعرفية الطبية</strong> (<span class="ltr">medical_simulation</span> — للأغراض البحثية والتعليمية فقط وليس للتشخيص السريري)</li>
    <li><strong>التعليم والتعلم التكيفي</strong> (<span class="ltr">education_learning</span>)</li>
    <li><strong>اتخاذ القرارات المعقدة</strong> (<span class="ltr">complex_decision</span>)</li>
    <li><strong>المدن الذكية والنقل</strong> (<span class="ltr">smart_cities</span>)</li>
    <li><strong>الاستدلال السيبراني الدفاعي</strong> (<span class="ltr">cybersecurity</span> — دفاعي وتعليمي فقط)</li>
    <li><strong>ذكاء الأعمال</strong> (<span class="ltr">business_intelligence</span>)</li>
    <li><strong>المحاكاة الاجتماعية والسلوكية</strong> (<span class="ltr">social_behavioral</span> — مجتمعات اصطناعية فقط)</li>
    <li><strong>القرارات البيئية</strong> (<span class="ltr">environmental</span>)</li>
    <li><strong>الوكلاء المستقلون</strong> (<span class="ltr">autonomous_agents</span>)</li>
  </ol>

  <!-- CH 13 -->
  <h2 class="chapter">13. شرح خوارزميات اتخاذ القرار والتنسيق</h2>
  <p>
    يعتمد اتخاذ القرار على خوارزمية <strong>التحليل متعدد المعايير (MCDA)</strong> المقترنة بحساب <strong>الندم المتوقع (Minimax Regret)</strong> والتحقق الصارم من القيود (<span class="ltr">budget</span> و<span class="ltr">max_risk</span>). عند اكتشاف خرق لقيد الميزانية أو المخاطرة، يرفع <span class="ltr">CriticAgent</span> رسالة تعارض (<span class="ltr">Conflict</span>) تُفعّل مرحلة إعادة التخطيط (<span class="ltr">replanning</span>) قبل الاعتماد النهائي للقرار.
  </p>

  <!-- CH 14 -->
  <h2 class="chapter">14. شرح الأسس الرياضية والمعادلات المستخدمة</h2>
  <p>تستند الوحدات المعرفية إلى معادلات رياضية صريحة مطابقة تماماً للكود المصدري:</p>
  <div class="formula">Ambiguity (Perception): A = 0.6 * missing_ratio + 0.4 * (1 - mean_reliability)</div>
  <div class="formula">Salience (Attention): S_i = 0.40 * severity_i + 0.35 * urgency_i + 0.25 * reliability_i</div>
  <div class="formula">Bayesian Posterior (Reasoning): P(H|E) = [P(E|H) * P(H)] / [P(E|H)*P(H) + P(E|~H)*(1 - P(H))]</div>
  <div class="formula">MCDA Utility (Decision): U(a) = Sum_k(w_k * score_k(a)) - risk_aversion * risk(a)</div>
  <div class="formula">Epistemic Uncertainty (Metacognition): U_epi = 1 - calibrated_confidence</div>

  <!-- CH 15 -->
  <h2 class="chapter">15. شرح الـ Simulation Lifecycle خطوة بخطوة</h2>
  <p>
    تمر كل محاكاة باثنتي عشرة مرحلة متسلسلة وموثقة: تهيئة الحالة (<span class="ltr">state_initialization</span>) ← الإدراك ← الانتباه ← الذاكرة ← الاستدلال ← التقييم الوجداني ← التخطيط ← محاكاة النتائج ← تقييم القرار ← مراجعة الناقد (مع إعادة التخطيط عند الحاجة) ← التعلم ← ما وراء المعرفة والإنهاء.
  </p>
  <div class="figure">
    <img src="${imgDataUri("FINAL_DELIVERY/MINDTRACE_Architecture_Diagrams/sequence_diagram.png")}" />
    <div class="caption">شكل (6): مخطط التسلسل (Sequence Diagram) لدورة حياة المحاكاة الكاملة</div>
  </div>

  <!-- CH 16 -->
  <h2 class="chapter">16. شرح الـ Multi-Agent Orchestration</h2>
  <p>
    يدير <span class="ltr">CognitiveOrchestrator</span> (<span class="ltr">backend/orchestration/coordinator.py</span>) تدفق التنفيذ عبر ناقل رسائل موحد (<span class="ltr">MessageBus</span>)، ويسجل زمن تنفيذ كل وكيل ومخرجاته في جدول <span class="ltr">agent_executions</span>، مما يسمح بقياس زمن الاستجابة لكل وكيل بدقة في صفحة التحليلات.
  </p>
  <div class="figure">
    <img src="${imgDataUri("FINAL_DELIVERY/MINDTRACE_Architecture_Diagrams/agent_interaction_diagram.png")}" />
    <div class="caption">شكل (7): مخطط تفاعل الوكلاء العشرة عبر ناقل الرسائل</div>
  </div>

  <!-- CH 17 -->
  <h2 class="chapter">17. شرح الـ Memory وReasoning وPlanning</h2>
  <p>
    يتميز نظام الذاكرة بخمسة مخازن مميزة علمياً: الذاكرة الحسية المؤقتة (<span class="ltr">Sensory Buffer</span>)، والذاكرة العاملة محدودة السعة (<span class="ltr">Working Memory</span> بسعة افتراضية 7 عناصر وفق قانون ميلر)، والذاكرة العرضية (<span class="ltr">Episodic</span>)، والدلالية (<span class="ltr">Semantic</span>)، وطويلة المدى (<span class="ltr">Long-Term</span>)، مع روابط ارتباطية (<span class="ltr">MemoryAssociationRecord</span>) بين العناصر.
  </p>
  <div class="figure">
    <img src="${imgDataUri("docs/assets/screenshots/05_memory_explorer.png")}" />
    <div class="caption">شكل (8): مستكشف الذاكرة (Memory Explorer) وتصنيف المخازن الخمسة</div>
  </div>

  <!-- CH 18 -->
  <h2 class="chapter">18. شرح Explainable AI (XAI)</h2>
  <p>
    يجمع نظام الذكاء القابل للتفسير بين <strong>التتبع الحتمي الكامل</strong> (عرض كل خطوة، أوزان المعايير، وحسابات المنفعة والندم) وبين <strong>التلخيص اللغوي الاختياري عبر Gemini API</strong> (<span class="ltr">OptionalGeminiAdapter</span> باستخدام نموذج <span class="ltr">gemini-3.5-flash-lite</span>) الذي يشرح القرار الموصى به بلغة بشرية واضحة دون تعديل أو تزييف أي رقم حتمي.
  </p>
  <div class="figure">
    <img src="${imgDataUri("docs/assets/screenshots/03_cognitive_studio.png")}" />
    <div class="caption">شكل (9): استوديو المعرفة (Cognitive Studio) مع التفسير التفاعلي من Gemini XAI</div>
  </div>

  <!-- CH 19 -->
  <h2 class="chapter">19. شرح الـ Attention والـ Perception</h2>
  <p>
    تقوم وحدة الإدراك بتوحيد الملاحظات الخام وحساب درجة الغموض، ثم تقوم وحدة الانتباه بترتيب الملاحظات حسب درجة البروز <span class="ltr">S_i</span> واختيار أعلى <span class="ltr">K</span> ملاحظات فقط مع قمع المشتتات منخفضة الأهمية. وفي معيار المشتتات الموثق (<span class="ltr">Attention Ground-Truth Benchmark</span>)، حقق تفعيل الانتباه دقة <strong>1.00</strong> مقارنة بـ <strong>0.50</strong> عند تعطيله.
  </p>

  <!-- CH 20 -->
  <h2 class="chapter">20. شرح الـ Learning and Replanning</h2>
  <p>
    يدعم النظام حلقة تعلم مغلقة (<span class="ltr">POST /simulations/{id}/feedback</span>) تحدّث معاملات التكيف وتسجل الفارق (<span class="ltr">learning_delta</span>). كما يفعّل <span class="ltr">CriticAgent</span> إعادة التخطيط تلقائياً عند تجاوز التكلفة للميزانية المحددة (كما هو مختبر في <span class="ltr">test_critic_conflict_and_replanning_under_tight_budget</span>).
  </p>

  <!-- CH 21 -->
  <h2 class="chapter">21. شرح الـ API Endpoints المهمة</h2>
  <table>
    <thead><tr><th>المسار (<span class="ltr">/api/v1/...</span>)</th><th>الطريقة</th><th>الوظيفة</th></tr></thead>
    <tbody>
      <tr><td class="ltr">/health</td><td>GET</td><td>فحص صحة الخادم والاتصال بقاعدة البيانات وحالة Gemini</td></tr>
      <tr><td class="ltr">/domains , /scenarios</td><td>GET / POST</td><td>استعراض المجالات الـ 10 وإنشاء والتحقق من السيناريوهات</td></tr>
      <tr><td class="ltr">/simulations/run</td><td>POST</td><td>تشغيل محاكاة معرفية كاملة وحفظ اللقطات والرسائل</td></tr>
      <tr><td class="ltr">/simulations/{id}/explain</td><td>POST</td><td>توليد شرح XAI للقرار عبر Gemini أو البديل الحتمي</td></tr>
      <tr><td class="ltr">/simulations/what-if</td><td>POST</td><td>مقارنة سببية بين التشغيل الأصلي وتعديل القيود/المعاملات</td></tr>
      <tr><td class="ltr">/experiments</td><td>POST</td><td>تشغيل دراسات الإزالة (<span class="ltr">Ablation Studies</span>) متعددة البذور</td></tr>
      <tr><td class="ltr">/reports/generate , /{id}/download</td><td>POST / GET</td><td>توليد وتنزيل تقارير CSV (مع UTF-8 BOM) وJSON</td></tr>
    </tbody>
  </table>

  <!-- CH 22 -->
  <h2 class="chapter">22. شرح الاختبارات والنتائج الفعلية</h2>
  <p>تم التحقق من النظام عبر ثلاث طبقات اختبار آلية ومباشرة:</p>
  <ul>
    <li><strong>اختبارات الخادم الخلفي (Pytest):</strong> اجتياز كامل الاختبارات على SQLite، والتحقق المباشر على حاويات <strong>PostgreSQL 16</strong> و<strong>Redis 7</strong> (29 اختباراً ناجحاً بنسبة 100% عند تشغيل الحاويات).</li>
    <li><strong>اختبارات الواجهة الأمامية (Vitest + Testing Library):</strong> اجتياز <strong>13 / 13</strong> اختباراً سلوكياً عبر جميع الصفحات الـ 14 وشريط التنقل العلوي وتبديل اللغة RTL/LTR.</li>
    <li><strong>اختبارات التصفح الحقيقي (Playwright + Edge):</strong> التحقق من 13 لقطة شاشة حقيقية على الموقع المنشور على Vercel مع <strong>0 أخطاء Console أو Page Errors</strong>.</li>
  </ul>

  <!-- CH 23 -->
  <h2 class="chapter">23. شرح الـ Performance Evaluation</h2>
  <p>
    استناداً إلى ملفات القياس الفعلية (<span class="ltr">research/results/performance_benchmark.json</span> و<span class="ltr">phase3_summary.json</span> عبر 180 تشغيلاً = 10 مجالات × 6 إعدادات × 3 بذور):
  </p>
  <table>
    <thead><tr><th>نقطة القياس / العملية</th><th>متوسط الزمن (ms)</th><th>P95 (ms)</th><th>ملاحظة علمية</th></tr></thead>
    <tbody>
      <tr><td class="ltr">GET /api/v1/health</td><td>1.409</td><td>2.265</td><td>استجابة فورية</td></tr>
      <tr><td class="ltr">POST /api/v1/simulations/run</td><td>14.441</td><td>16.408</td><td>تشغيل كامل للوحدات الـ 9 والوكلاء الـ 10</td></tr>
      <tr><td class="ltr">POST /api/v1/reports/generate</td><td>6.791</td><td>7.169</td><td>توليد وحفظ التقرير</td></tr>
    </tbody>
  </table>
  <div class="note">
    <strong>تفسير علمي أمين لـ <span class="ltr">std_utility = 0.0</span>:</strong> أظهر تحليل الإزالة أن الانحراف المعياري للمنفعة عبر البذور الثلاث (42، 43، 44) يساوي 0.0 لأن محرك MCDA حتمي بالكامل بالنسبة لنفس المدخلات، وهو سلوك رياضي متوقع ومُوثق لضمان قابلية إعادة الإنتاج.
  </div>
  <div class="figure">
    <img src="${imgDataUri("docs/assets/screenshots/08_experiment_lab.png")}" />
    <div class="caption">شكل (10): مختبر التجارب (Experiment Lab) ومقارنة المنفعة والثقة</div>
  </div>

  <!-- CH 24 -->
  <h2 class="chapter">24. شرح إعداد وتشغيل المشروع محليًا</h2>
  <div class="code">git clone https://github.com/Domaduios/MINDTRACE.git
cd MINDTRACE
docker compose up -d db redis
backend\\.venv\\Scripts\\alembic.exe -c backend\\alembic.ini upgrade head
backend\\.venv\\Scripts\\uvicorn.exe backend.main:app --reload --port 8000
cd frontend &amp;&amp; npm install &amp;&amp; npm run dev</div>

  <!-- CH 25 -->
  <h2 class="chapter">25. شرح Docker وPostgreSQL وRedis</h2>
  <p>
    يوفر ملف <span class="ltr">docker-compose.yml</span> حاويتين صحيتين: <strong>PostgreSQL 16 Alpine</strong> (<span class="ltr">mindtrace-db</span>) لتخزين البيانات العلائقية، و<strong>Redis 7 Alpine</strong> (<span class="ltr">mindtrace-redis</span>) لمشاركة عدادات تحديد معدل الطلبات (<span class="ltr">Rate Limiting</span>) بين عدة خوادم عاملة (<span class="ltr">Multi-Worker</span>) باستخدام عمليات ذرية.
  </p>

  <!-- CH 26 -->
  <h2 class="chapter">26. شرح الـ Deployment</h2>
  <p>
    تم نشر المنصة بالكامل على <strong>Vercel</strong> عبر <span class="ltr">vercel.json</span> و<span class="ltr">api/index.py</span> مع ربطها بقاعدة بيانات <strong>Neon Serverless PostgreSQL</strong> السحابية ومفاتيح البيئة المؤمّنة (<span class="ltr">DATABASE_URL</span>، <span class="ltr">GEMINI_API_KEY</span>، <span class="ltr">ENABLE_EXTERNAL_LLM</span>). تم اختبار الرابط العام <span class="ltr">https://mindtrace-platform-jet.vercel.app</span> والتحقق من عمل الواجهة، الـ API، المحاكاة، XAI، وتصدير CSV.
  </p>

  <!-- CH 27 -->
  <h2 class="chapter">27. شرح كيفية استخدام النظام</h2>
  <ol>
    <li>افتح لوحة التحكم (<span class="ltr">Dashboard</span>) لاستعراض الإحصائيات والوحدات التسع.</li>
    <li>انتقل إلى <strong>Scenario Builder</strong> لاختيار مجال وقالب جاهز أو تعديل القيود والملاحظات.</li>
    <li>اضغط <strong>Run</strong> لفتح <strong>Cognitive Studio</strong> ومتابعة المراحل الـ 12 وطلب شرح <strong>Explain (XAI)</strong>.</li>
    <li>افتح <strong>Decision Lab</strong> لمقارنة البدائل والمنفعة والمخاطرة والندم، ثم <strong>What-If Simulator</strong> لاختبار تغيّر القيود.</li>
    <li>صدّر النتائج من <strong>Reports</strong> بصيغة CSV متوافقة تماماً مع Excel للغة العربية والإنجليزية.</li>
  </ol>
  <div class="figure">
    <img src="${imgDataUri("docs/assets/screenshots/06_decision_lab.png")}" />
    <div class="caption">شكل (11): مختبر القرارات (Decision Lab) وتحليل MCDA للبدائل</div>
  </div>

  <!-- CH 28 -->
  <h2 class="chapter">28. سيناريو عملي كامل لتشغيل Simulation</h2>
  <p>
    في تجربة حية على المنصة المنشورة لمجال <strong>Decision Making المعقد (<span class="ltr">complex_decision</span>)</strong> ببذرة عشوائية 42: قام <span class="ltr">PerceptionAgent</span> و<span class="ltr">AttentionAgent</span> بترتيب مدخلات الشبكة الكهربائية، واختار <span class="ltr">DecisionAgent</span> البديل <em>Conservative Observation &amp; Reserve</em> بمنفعة متوقعة <strong>0.7117</strong> وثقة معايرة <strong>84.3%</strong> وعدم يقين معرفي <strong>15.7%</strong>، ثم أنتج محول Gemini XAI ملخصاً تفسيرياً دقيقاً وتم تنزيل تقرير CSV متكامل (2,324 بايت مع UTF-8 BOM).
  </p>
  <div class="figure">
    <img src="${imgDataUri("docs/assets/screenshots/07_what_if.png")}" />
    <div class="caption">شكل (12): مقارنة "ماذا لو" (What-If Simulator) وتأثير تغيير الميزانية والمخاطرة</div>
  </div>

  <!-- CH 29 -->
  <h2 class="chapter">29. المشكلات المحتملة وطريقة حلها</h2>
  <ul>
    <li><strong>تعارض منفذ PostgreSQL 5432 محلياً:</strong> تم تعيين المنفذ الخارجي في <span class="ltr">docker-compose.yml</span> إلى <span class="ltr">5433:5432</span>.</li>
    <li><strong>تعذر اتصال Redis محلياً:</strong> يتراجع <span class="ltr">RateLimitMiddleware</span> تلقائياً بأمان إلى الذاكرة المحلية دون تعطيل التطبيق.</li>
    <li><strong>تشغيل عدة عمال Serverless مع البذر الأولي (Seeding):</strong> تم تأمين <span class="ltr">seed_database</span> بمعالجة <span class="ltr">IntegrityError</span> لضمان عدم فشل التشغيل المتزامن على Vercel.</li>
    <li><strong>ظهور الحروف العربية مشوهة في Excel:</strong> تم حلها بإضافة علامة <span class="ltr">UTF-8 BOM (\\ufeff)</span> في بداية جميع ملفات CSV المصدرة.</li>
  </ul>

  <!-- CH 30 -->
  <h2 class="chapter">30. الخاتمة والمراجع</h2>
  <p>
    حقق مشروع <strong>MINDTRACE</strong> تكاملاً حقيقياً بين النظرية المعرفية الحسابية والهندسة البرمجية الحديثة: نواة معرفية من 9 وحدات، 10 وكلاء، 10 مجالات، 14 صفحة ويب معادة التصميم، اختبارات شاملة، توثيق علمي أمين، ونشر سحابي فعلي على Vercel وNeon PostgreSQL.
  </p>
  <ul>
    <li>Anderson, J. R. (2007). <em>How Can the Human Mind Occur in the Physical Universe?</em> (ACT-R Cognitive Architecture).</li>
    <li>Miller, G. A. (1956). <em>The Magical Number Seven, Plus or Minus Two</em> (Working Memory Capacity).</li>
    <li>Keeney, R. L., &amp; Raiffa, H. (1993). <em>Decisions with Multiple Objectives</em> (MCDA Foundations).</li>
    <li>FastAPI, SQLAlchemy, React Flow, Recharts, Neon PostgreSQL &amp; Google Gemini API Official Documentation.</li>
  </ul>

</body>
</html>`;

async function main() {
  const tmpHtml = path.resolve("docs/assets/_arabic_guide.html");
  fs.writeFileSync(tmpHtml, html, "utf-8");

  const browser = await chromium.launch({
    executablePath: EDGE_PATH,
    headless: true,
    args: ["--no-sandbox", "--disable-gpu"],
  });
  const page = await browser.newPage();
  await page.goto(`file:///${tmpHtml.replace(/\\/g, "/")}`, { waitUntil: "networkidle" });
  await page.pdf({
    path: path.resolve("شرح المشروع.pdf"),
    format: "A4",
    printBackground: true,
    displayHeaderFooter: false,
  });
  await browser.close();
  fs.unlinkSync(tmpHtml);
  console.log("Generated شرح المشروع.pdf successfully.");
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
