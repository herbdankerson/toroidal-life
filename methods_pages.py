"""Supporting plain-English reference guides for Toroidal.life (/methods/*)."""

METHODS_PAGES = [
    {
        "slug": "lean-4-formal-verification",
        "title": "What Is Lean 4? (And What '0 sorry' Actually Means)",
        "seo_title": "What Is Lean 4? Formal Math Proofs Explained",
        "description": "A plain-English guide to the Lean 4 proof assistant, what '0 sorry' and '0 external axioms' guarantee, what Lean cannot prove, and how to read our .lean proof files.",
        "kicker": "Proof Guide",
        "standfirst": "Why we attach .lean files to our physics audits, what a proof assistant actually checks, and where formal math stops and real-world data begins.",
        "body_html": """
<p>If you click the Research Files sidebar on our physics audits, you will see a downloadable file ending in <code>.lean</code>. Most readers have never heard of Lean 4, so here is what it is in plain English.</p>

<h2>A compiler for math proofs</h2>
<p>Lean 4 is an open-source programming language and mathematical proof assistant originally developed at Microsoft Research and now used by mathematicians like Terence Tao to verify complex theorems. Normal code checks whether a program runs. Lean 4 checks whether every single logical step in a mathematical argument is actually true.</p>
<p>When we write a blog post or a technical paper, it is easy for a human or an AI to slip a decimal point, drop a squared term, or accidentally claim a number is "more than 10 times larger" when it is only 8.5 times larger. Lean 4 refuses to compile a file if even one inequality is off by a single digit.</p>

<h2>What "0 sorry" and "0 external axioms" mean</h2>
<p>In Lean 4, a writer can temporarily skip a hard proof step by typing the keyword <code>sorry</code>. Think of <code>sorry</code> as a "trust me, I'll prove this later" placeholder. A file with <strong>0 sorry</strong> means zero steps were skipped.</p>
<p>Similarly, <strong>0 external axioms</strong> means we did not smuggle in any custom unproven assumptions. Every inequality rests solely on standard arithmetic built into Lean's core logic.</p>

<h2>What Lean 4 does NOT prove</h2>
<p>This boundary matters just as much as the proof itself. A proof assistant can only check that your <em>conclusions</em> follow strictly from your <em>inputs</em>. It cannot walk into a lab, measure the speed of an airplane, or inspect a lunar crater.</p>
<ul>
  <li><strong>What Lean proves:</strong> Given a 1964 Boeing 707 design speed of 180 mph (119.3 metric tons) and an impact speed of 540 mph (124 metric tons), the kinetic energy ratio is strictly greater than 9.3 to 1. No rounding error, no hand-waving.</li>
  <li><strong>What primary data proves:</strong> That the 1964 design check really used 180 mph and that radar/flight records really measured 540 to 590 mph. That is why every audit pairs formal bounds with clickable primary PDFs and independent measurements.</li>
</ul>

<h2>How to read a .lean file in 60 seconds</h2>
<p>You do not need to be a programmer to check one of our proofs. Most of our theorems use Lean's built-in <code>omega</code> solver on exact whole numbers (we multiply out decimals so floating-point rounding never enters the calculation). For example:</p>
<pre><code>theorem ua175_540mph_ke_gt_9x_design :
    (93 : Nat) * (1193 * 180 * 180) &lt; 10 * (1240 * 540 * 540) := by
  omega</code></pre>
<p>Read that line like a balance scale: left side is <code>9.3</code> times the 1964 design energy (multiplied by 10 to stay in whole numbers), and right side is the 540 mph impact energy. Because the left side is strictly smaller than the right side, the inequality holds unconditionally. You can verify the same arithmetic yourself in any calculator or Python shell.</p>

<p><strong>Next guides:</strong> <a href="/methods/reading-our-physics-proofs/">How to Read Our Physics Proofs</a> &middot; <a href="/methods/zero-institutional-trust-audits/">How Our First-Principles Audits Work</a> &middot; <a href="/methods/">All Methods Guides</a></p>
""",
    },
    {
        "slug": "zero-institutional-trust-audits",
        "title": "How Our First-Principles Audits Work",
        "seo_title": "Zero-Institutional-Trust Audit Methodology",
        "description": "How Toroidal.life audits controversial engineering and science claims without appealing to government authority or unverified skepticism.",
        "kicker": "Methodology",
        "standfirst": "Appealing to official authority never settles a physics question, and neither does a viral clip. Here is the three-layer filter every claim passes through.",
        "body_html": """
<p>Most online debates over controversial historical or technical events get stuck in the same trap: one side says "trust the official report," and the other side says "the government lied, so the opposite must be true." Neither side checks the underlying math.</p>

<h2>Our three-layer verification stack</h2>
<ol>
  <li><strong>First-principles physics and formal bounds:</strong> Before citing any institution, we write down the governing physical law (conservation of energy, Fourier heat conduction, vacuum ballistics, radiation dose integrals, or linear thermal expansion) and check whether the claim is even physically possible. Core inequalities are formalized in <a href="/methods/lean-4-formal-verification/">Lean 4</a> so no arithmetic slips through.</li>
  <li><strong>Primary records over secondary summaries:</strong> Whenever a claim quotes or criticizes a federal agency, court case, or engineering specification, we pull the original PDF or docket directly (NIST NCSTAR reports, FEMA 403, Grumman flight manuals, federal FOIA opinions) rather than quoting Wikipedia, news articles, or social posts.</li>
  <li><strong>Independent third-party replication:</strong> Where an official agency could have a conflict of interest, we look for measurements the agency does not control: foreign space agencies (ISRO, JAXA), university observatories, independent forensic microscopy labs, and outside university finite-element studies.</li>
</ol>

<h2>Why our verdicts are not always all-or-nothing</h2>
<p>Real audits follow the evidence wherever it lands. Sometimes every single skeptical claim fails basic physics. Other times, the physics refutes one set of claims while primary records confirm genuine forensic gaps, missing evidence, or sealed simulation inputs that deserve scrutiny. Separating what fails math from what remains genuinely unresolved is the whole point of auditing from first principles.</p>

<p><strong>Next guides:</strong> <a href="/methods/lean-4-formal-verification/">What Is Lean 4?</a> &middot; <a href="/methods/primary-data-vs-secondary-claims/">Primary Records vs. Secondary Commentary</a> &middot; <a href="/methods/">All Methods Guides</a></p>
""",
    },
    {
        "slug": "reading-our-physics-proofs",
        "title": "How to Read Our Physics Proofs (Without a Math Degree)",
        "seo_title": "Plain-English Guide to Our Physics Equations",
        "description": "A plain-English cheat sheet for the five core physics equations used across Toroidal.life audits: kinetic energy, Fourier heat diffusion, ballistic drag, blackbody glow, and exact integer scaling.",
        "kicker": "Physics Field Guide",
        "standfirst": "Five everyday physics formulas do 90% of the heavy lifting across our audits. Here is what each one means in plain English.",
        "body_html": """
<p>You do not need an engineering degree to check the math in our articles. Almost every quantitative claim we test comes down to five basic physical laws.</p>

<h2>1. Quadratic kinetic energy (E = ½ × mass × speed²)</h2>
<p>Because speed is <strong>squared</strong>, moving twice as fast does not double the impact energy. It multiplies impact energy by four. Moving three times as fast multiplies energy by nine. Whenever someone compares two impacts using only weight and ignores speed, the square term is where the error hides.</p>

<h2>2. Fourier thermal diffusion (L = √(2 × α × t))</h2>
<p>Heat does not teleport across solid metal. How far heat conducts along a solid beam depends on the square root of time (<code>t</code>) and the material's thermal diffusivity (<code>α</code>). Because of that square root, doubling the time only moves heat 41% farther. In solid structural carbon steel, heat conducts less than 1.3 feet in 102 minutes.</p>

<h2>3. Vacuum vs. air-drag ballistics</h2>
<p>On Earth, tiny dust grains stop almost immediately because air resistance overwhelms their tiny mass. In a vacuum, air drag vanishes completely and every grain follows a clean parabola governed only by launch speed and gravity. That is why fine dust kicked up in lunar vacuum travels over 100 times farther than identical dust in Earth air.</p>

<h2>4. Emissivity and the Draper point (525 °C)</h2>
<p>Color alone does not tell you a material's exact temperature unless you know its surface <strong>emissivity</strong> (how efficiently it radiates light). Any high-emissivity object begins visibly glowing dull red around 525 °C (the Draper point) and glows bright orange-yellow between 700 and 900 °C. Pure mirror-like liquid aluminum has very low emissivity and looks silver, while oxide slag, glass, and burning plastics mixed into it have high emissivity and glow bright orange at the same temperature.</p>

<h2>5. Exact integer scaling (why our Lean files multiply by 10,000)</h2>
<p>Computers store decimals like <code>9.80665</code> as binary approximations. To eliminate floating-point rounding completely, our <a href="/methods/lean-4-formal-verification/">Lean 4</a> files multiply both sides of an inequality by a power of 10 so every number is an exact whole integer. Multiplying both sides of <code>a &lt; b</code> by a positive number never changes whether the inequality is true.</p>

<p><strong>Next guides:</strong> <a href="/methods/lean-4-formal-verification/">What Is Lean 4?</a> &middot; <a href="/methods/zero-institutional-trust-audits/">How Our First-Principles Audits Work</a> &middot; <a href="/methods/">All Methods Guides</a></p>
""",
    },
    {
        "slug": "primary-data-vs-secondary-claims",
        "title": "Primary Records vs. Secondary Commentary",
        "seo_title": "Primary Sources vs Secondary Claims Explained",
        "description": "Why Toroidal.life links directly to original federal PDFs, court rulings, orbiter datasets, and full transcripts instead of secondary summaries or clips.",
        "kicker": "Source Standards",
        "standfirst": "Short clips and secondhand summaries routinely drop the exact caveats that decide an engineering question. Here is why we always link the raw document.",
        "body_html": """
<p>When a 300-page engineering report gets compressed into a 45-second social video or a three-paragraph news blurb, the most important qualifiers almost always disappear: sample sizes, test conditions, errata revisions, and what the authors explicitly said they did <em>not</em> model.</p>

<h2>What counts as a primary source in our audits</h2>
<ul>
  <li><strong>Original technical reports and errata:</strong> Full PDFs from NIST, FEMA, NASA, Grumman, university engineering departments, and peer-reviewed mechanics journals, linked directly so you can read the exact page and figure number yourself.</li>
  <li><strong>Raw or unedited transcripts:</strong> When auditing a documentary or lecture series, we pull the complete closed-caption transcript of the full presentation rather than relying on a critic's paraphrase.</li>
  <li><strong>Court dockets and statutory text:</strong> When a dispute involves FOIA withholding or legal obligations (such as lease terms or NCST Act exemptions), we link the actual court opinion rather than commentary about it.</li>
  <li><strong>Independent sensor and lab data:</strong> Foreign orbital imagery (ISRO, JAXA), observatory laser timing logs, and independent forensic microscopy reports.</li>
</ul>

<h2>Why we link everything openly</h2>
<p>Every link in our articles and PDFs is there so you never have to take our word for it. If you disagree with a conclusion, you have the exact source PDF, the exact equation, and the exact <a href="/methods/lean-4-formal-verification/">Lean 4 proof file</a> right in front of you to check where our numbers came from.</p>

<p><strong>Next guides:</strong> <a href="/methods/zero-institutional-trust-audits/">How Our First-Principles Audits Work</a> &middot; <a href="/methods/reading-our-physics-proofs/">How to Read Our Physics Proofs</a> &middot; <a href="/methods/">All Methods Guides</a></p>
""",
    },
]
