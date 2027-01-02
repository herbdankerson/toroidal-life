---
title: "Forget NIST: We Audited 9/11 Engineering Claims From First Principles"
seo_title: "Forget NIST: 9/11 Engineering Claims Audited"
date: 2027-01-01
category: hot-takes-cold-facts
featured: false
cover: /assets/images/cover-wtc-audit.svg
og_image: /assets/images/og-wtc-audit.png
credit: "Diagram: Toroidal.life Engineering Audit (Python + Lean 4 Bounds)"
stats: "18 | Claims Audited; 6.2x-11.2x | 767 vs. 1964 707 KE; < 0.38 m | Steel Heat Diffusion (102m); 2.25 s / 0 | WTC 7 Free Fall / Saved Steel"
summary: "We audited 18 engineering claims from Architects & Engineers for 9/11 Truth using raw mechanics, Lean 4 bounds, OpenSeesPy models, and NIST/UAF data."
read_aloud: /assets/audio/wtc-911-article-narration-kokoro.m4a
read_aloud_title: "Read-aloud article narration (33 min, Kokoro-82M)"
pdf: /assets/papers/wtc-first-principles-audit.pdf
lean: /assets/papers/WtcPhysicsVerification.lean
ads: true
tags: 9/11 physics audit, wtc 7 free fall, nist ncstar 1a, leroy hulsey uaf wtc 7, bazant collapse mechanics, architects and engineers for 9/11 truth, controlled demolition physics
---

You do not need to trust a federal agency to audit the September 11 collapses of World Trade Center 1, World Trade Center 2, and World Trade Center 7, and you should not dismiss licensed architects and structural engineers without checking their equations first. Applying raw physics and primary engineering records produces a sharp split.

We pulled the complete closed-caption transcripts of the two flagship presentations from Architects & Engineers for 9/11 Truth: Richard Gage's full 2-hour [9/11: Blueprint for Truth (2008 studio edition)](https://www.youtube.com/watch?v=b6SimTOd2xE) and the 2h 15m documentary [9/11: Explosive Evidence: Experts Speak Out (2011)](https://www.youtube.com/watch?v=X-V1CiuGMJo). Then we tested every concrete engineering claim against raw physics, machine-checked algebraic bounds ([WtcPhysicsVerification.lean](/assets/papers/WtcPhysicsVerification.lean)), primary [NIST NCSTAR final reports](https://www.nist.gov/el/final-reports-nist-world-trade-center-disaster-investigation), [FEMA 403](https://people.duke.edu/~hpgavin/cee421/fema403_index.html), and independent structural engineering studies.

The result splits cleanly in two. Most of the Twin Towers physics, heat-transfer, impact-energy, and nano-thermite arguments fail first-principles mechanics and independent lab testing. At the same time, several of the forensic, procedural, and Building 7 modeling critiques point to real, documented failures in the official record that remain genuinely unresolved.

## Why zero institutional trust works both ways

Telling skeptical readers to trust a federal agency does not answer a mechanics question. Equally, citing a petition of architects and engineers does not override conservation of energy or Fourier's law of heat conduction.

Every claim below faces three independent checks:

1. Reproducible physics and structural mechanics calculations, backed by exact rational inequalities in [WtcPhysicsVerification.lean](/assets/papers/WtcPhysicsVerification.lean) and our [6-page technical PDF](/assets/papers/wtc-first-principles-audit.pdf).
2. Direct verification against primary federal reports ([NIST NCSTAR 1](https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1.pdf), [NCSTAR 1-3](https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1-3.pdf), [NCSTAR 1-6B](https://www.govinfo.gov/content/pkg/GOVPUB-C13-23e14f0c930d6bccd20bc1a8f3dcf6a6/pdf/GOVPUB-C13-23e14f0c930d6bccd20bc1a8f3dcf6a6.pdf), [NCSTAR 1A](https://www.govinfo.gov/content/pkg/GOVPUB-C13-4d4c17460292ee57ef313f6491fa8d1e/pdf/GOVPUB-C13-4d4c17460292ee57ef313f6491fa8d1e.pdf), [NCSTAR 1-9](https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1-9.pdf), and [FEMA 403](https://people.duke.edu/~hpgavin/cee421/fema403_index.html)).
3. Independent university and forensic lab work, including [Bažant, Le, Greening, and Benson (2008)](https://www.researchgate.net/publication/228929194_Collapse_of_world_trade_center_towers_what_did_and_did_not_cause_it), Dr. James Millette's 2012 MVA Scientific Consultants dust microscopy, and [Dr. J. Leroy Hulsey's 2020 University of Alaska Fairbanks WTC 7 report](https://files.wtc7report.org/file/public-download/A-Structural-Reevaluation-of-the-Collapse-of-World-Trade-Center-7-March2020.pdf).

## Part 1: Claims invalidated by first-principles physics and lab testing

### 1. Boeing 707 design impact vs. Boeing 767 kinetic energy

:::take
Hot Take: The Twin Towers were built to survive a Boeing 707 flying faster than the 9/11 Boeing 767s, so the impacts carried roughly equal kinetic energy.
Cold Facts: The 1964 structural check modeled a Boeing 707 lost in fog on landing approach at 180 mph (0.39 GJ). Flight 11 (440 to 470 mph) and Flight 175 (540 to 590 mph) delivered 2.40 to 4.31 GJ, which is 6.2x to 11.2x the design kinetic energy.
:::

In *Blueprint for Truth*, Richard Gage argues that the Twin Towers were built to survive a Boeing 707 strike with the same kinetic energy as a Boeing 767, claiming the 707 flew faster (500 mph vs. 400 mph). That reverses the actual 1964 structural design envelope.

Lead structural engineers John Skilling and Leslie Robertson checked the towers against a Boeing 707 lost in fog on landing approach at **180 mph** (80.47 m/s) with a weight of 263,000 lb (119.3 metric tons). Kinetic energy scales with the square of speed (E = ½ × mass × speed²):

- **1964 Boeing 707 design check (180 mph, 119.3 metric tons):** 0.39 gigajoules (GJ)
- **American Airlines Flight 11 (440 to 470 mph, ~124 metric tons):** 2.40 to 2.74 GJ (**6.2x to 7.1x** the design kinetic energy)
- **United Airlines Flight 175 (540 to 590 mph, ~124 metric tons):** 3.61 to 4.31 GJ (**9.4x to 11.2x** the design kinetic energy)

Both towers survived the initial impacts despite absorbing up to an order of magnitude more kinetic energy than the 1964 landing-approach check assumed. The impacts did not bring the towers down directly; they severed core and perimeter columns and stripped spray-on fireproofing across multiple floors.

![NIST illustration showing vertical aircraft impact locations and structural zones on WTC 1 and WTC 2](/assets/images/wtc/wtc-impact-locations.webp)
*Public-domain illustration via [NIST / Wikimedia Commons](https://commons.wikimedia.org/wiki/File:World_Trade_Center_9-11_Attacks_Illustration_with_Vertical_Impact_Locations_SV.png): Vertical impact zones on the North Tower (floors 93 to 99) and South Tower (floors 77 to 85).*

### 2. The "100,000-ton steel heat sink" fallacy

:::take
Hot Take: Like a metal spoon held over a stove, 100,000 tons of connected steel would conduct fire heat away before any columns could weaken.
Cold Fact: By Fourier's law of heat conduction, thermal diffusion in structural carbon steel travels only 0.28 meters (0.91 feet) in 56 minutes and 0.37 meters (1.23 feet) in 102 minutes. A 1,368-foot steel skeleton cannot act as a rapid heat sink for a 60-foot burning office bay.
:::

Gage compares the WTC steel frame to a metal spoon held over a stove, arguing that an 1,800°F fire would conduct straight into the surrounding 100,000 tons of steel and cool down before weakening any columns.

That fails Fourier's law of heat conduction. The distance heat conducts through a solid over time t is roughly L = √(2 × α × t). For structural carbon steel (thermal conductivity 45 W/(m·K), density 7,850 kg/m³, specific heat 500 J/(kg·K)), thermal diffusivity α is about 1.15 × 10⁻⁵ m²/s:

- **After 56 minutes (WTC 2):** about 0.28 meters (**0.91 feet**)
- **After 102 minutes (WTC 1):** about 0.37 meters (**1.23 feet**)

Heat moves barely one foot along solid structural steel in an hour. A 1,368-foot steel skeleton cannot act as a rapid heat sink for a 60-foot burning office bay.

![NIST NCSTAR 1-1 Figure 2-4 showing typical WTC tower floor plan with 47 core columns and perimeter tube](/assets/images/wtc/wtc-typical-floor-plan.webp)
*Public-domain diagram via [NIST NCSTAR 1-1 / Wikimedia Commons](https://commons.wikimedia.org/wiki/File:NIST_NCSTAR_1-1_-_Fig_2-4_-_Typical_WTC_tower_floor_plan.png): Typical WTC tower floor layout showing the 47 interior core box columns, 240 closely spaced perimeter columns, and 60-foot open office spans.*

### 3. Fire temperatures, steel yield strength, and UL ASTM E119 furnace tests

:::take
Hot Take: Jet fuel burns around 750°F, steel doesn't melt until 2,750°F, and UL furnace tests proved WTC floor trusses survived 2,000°F without collapsing.
Cold Facts: Ventilation-controlled office and Jet A-1 fires reach 800 to 1,000°C (1,472 to 1,832°F), and structural steel loses half its yield strength by 550 to 600°C without melting. The four UL furnace specimens wore intact 3/4-inch spray-on fireproofing, not bare steel stripped by a 500 mph airliner impact.
:::

In *Experts Speak Out*, Robert Podolski asserts that jet fuel burns at around 750°F, far too cool to weaken steel. Standard compartment fire thermodynamics contradicts this. Ventilation-controlled office and Jet A-1 fires routinely reach **800 to 1,000°C (1,472 to 1,832°F)**. Structural carbon steel does not need to melt (~1,500°C) to lose load capacity. Under Eurocode 3 and NIST annealing data ([NCSTAR 1-3](https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1-3.pdf)), structural steel begins creeping under service loads around 450°C, loses roughly half its yield strength by 550 to 600°C, and drops to 15 to 23% of its cold strength between 600 and 700°C.

Both films cite Underwriters Laboratories' ASTM E119 furnace tests ([NIST NCSTAR 1-6B](https://www.govinfo.gov/content/pkg/GOVPUB-C13-23e14f0c930d6bccd20bc1a8f3dcf6a6/pdf/GOVPUB-C13-23e14f0c930d6bccd20bc1a8f3dcf6a6.pdf)), where WTC floor trusses sagged only 4 to 6 inches at 2,000°F without collapsing. Those four UL specimens carried intact 3/4-inch spray-on fireproofing, not bare steel stripped by a 500 mph airliner impact. Similarly, the claim that NIST's paint-cracking study proved WTC steel never exceeded 250°C (452°F) leaves out NIST's explicit sampling limit in NCSTAR 1-3C: the 21 tested exterior panels made up only ~3% of fire-floor perimeter panels (and less than 1% of core columns), overwhelmingly recovered from cooler exterior areas.

Temperature drives collapse initiation, while gravity drives the fall itself. Carbon steel expands by roughly 12 microns per meter per °C, so a 15-meter floor truss heated by 500°C tries to lengthen by about 9 cm (3.5 inches), pulling perimeter columns inward and shearing connections as the heated steel softens. Once the impact zone failed, the upper block dropped one story (3.7 m) onto cold, undamaged lower steel, delivering 3.9x to 8.7x the plastic stopping capacity of the story below. Heat started the failure; gravity crushed the cold steel underneath.

![NIST diagram of the WTC composite open-web steel floor truss system and perimeter connection](/assets/images/wtc/wtc-floor-truss-system.webp)
*Public-domain diagram via [NIST / Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Wtc_floor_truss_system.png): Prefabricated WTC composite floor truss assembly connecting the 4-inch lightweight concrete floor slab to the exterior spandrel wall.*

### 4. Twin Towers collapse speed, Newton's 3rd Law, and the energy budget

:::take
Hot Take: The Twin Towers fell at free-fall speed, and by Newton's 3rd Law a 15-story upper block should have stalled after crushing 15 lower stories.
Cold Facts: Vacuum free fall from 417 m takes 9.22 s, while the crush front ran 11 to 14+ s (0.43g to 0.70g). Dropping one story (3.7 m) gave the upper block 1.96 GJ (WTC 1) to 4.35 GJ (WTC 2) of kinetic energy, exceeding one undamaged story's plastic stopping capacity (0.47 to 0.50 GJ) by 3.9x to 8.7x.
:::

Vacuum free fall from WTC 1's 417-meter roof takes √(2h / g) = **9.22 seconds** (9.20 seconds for WTC 2 at 415 meters). While loose exterior debris reached the ground in 10 to 11 seconds, the crush front and seismic signal ran 11 to 14+ seconds, corresponding to an average downward acceleration of **0.43g to 0.70g**, strictly slower than free fall.

Gage and David Chandler argue from Newton's 3rd Law that a 15-story upper block should stall after crushing 15 lower stories. That confuses equal and opposite forces at an interface with energy dissipation capacity. Once WTC 1's upper block (~54,000 metric tons above floor 98) dropped through one story height (3.7 meters), it acquired:

- **WTC 1 upper block (54,000 metric tons dropping 3.7 m):** **1.96 GJ** of impact kinetic energy
- **WTC 2 upper block (120,000 metric tons dropping 3.7 m):** **4.35 GJ** of impact kinetic energy

Independent continuum-mechanics analysis by [Bažant and Zhou (2002) and Bažant, Le, Greening, and Benson (2008)](https://www.researchgate.net/publication/228929194_Collapse_of_world_trade_center_towers_what_did_and_did_not_cause_it) calculated the maximum plastic buckling energy absorption of one entire undamaged story of WTC columns at **0.47 to 0.50 GJ**. On the very first story impact, the falling kinetic energy exceeded the plastic stopping capacity of the story below by **3.9x (WTC 1) to 8.7x (WTC 2)**, and the energy surplus compounded with every floor swept into the moving mass.

### 5. Concrete pulverization, "50x energy," and lower-floor "squibs"

:::take
Hot Take: Pulverizing 90,000 tons of concrete into fine dust took 10x to 50x the building's gravitational energy, and horizontal puffs below the crush zone prove demolition squibs.
Cold Facts: Impact comminution theory shows grinding the lightweight concrete floor slabs consumes less than 10% (~40 GJ) of the available gravitational potential energy (~816 GJ). Compressing each 64 m by 64 m story in under 0.1 seconds forced trapped air out through shafts and windows at 460+ mph.
:::

Gage converts a tower's gravitational potential energy to 110,000 kWh (396 GJ; at 450,000 metric tons with center of mass near 185 m, total gravitational potential energy is ~816 GJ) and asserts that expanding the dust clouds and pulverizing 90,000 tons of concrete required 10x to 50x that energy. Bažant et al. (2008) showed from impact comminution theory that grinding the lightweight concrete floor slabs into 0.01 to 0.1 mm dust consumes **less than 10%** (~40 GJ) of the available gravitational energy.

As each 64 m by 64 m by 3.69 m story compressed in less than 0.1 seconds, conservation of mass forced trapped air out through elevator shafts and perimeter openings at average exit speeds above 200 m/s (~460 mph), with local pressure spikes near Mach 1. That overpressure explains both the localized high-speed dust jets ("squibs") blowing out windows dozens of floors below the crush zone and the loud booms described in firefighter oral histories.

![Post-9/11 NOAA and NIST aerial view of the World Trade Center site with original building outlines overlaid](/assets/images/wtc/wtc-site-after-911.webp)
*Public-domain aerial map via [NOAA / NIST / Wikimedia Commons](https://commons.wikimedia.org/wiki/File:World_Trade_Center_Site_After_9-11_Attacks_With_Original_Building_Locations.jpg): Post-collapse debris distribution across the World Trade Center plaza with original building footprints overlaid.*

### 6. Molten metal, the WTC 2 pour, and the melting-point spectrum

:::take
Hot Take: Molten aluminum looks silver like mercury, so the bright orange-yellow liquid pouring from WTC 2 and the glowing pools reported under the rubble for weeks had to be molten steel from thermite.
Cold Facts: Glowing orange-yellow liquid at 700 to 1,000°C does not require melted structural steel (1,370 to 1,540°C). Lead (327°C), zinc (420°C), aircraft aluminum alloys (475 to 640°C), pure aluminum (660.3°C), window glass (700 to 850°C), and the iron-oxide-sulfide eutectic (925 to 988°C) all liquefy inside ordinary building fires. Thermite flashes in seconds to minutes and cannot sustain glowing rubble pools for weeks, though NIST never bench-tested the WTC 2 pour.
:::

Former aluminum smelter engineer Gary Warner argues in *Experts Speak Out* that molten aluminum looks silver like mercury, so the bright orange-yellow stream pouring from WTC 2's northeast corner near the 80th floor had to be molten iron from thermite. Pure liquid aluminum (melting point 660.3°C) has a low surface emissivity (~0.12), so it reflects daylight and looks silvery in a clean crucible. Above the Draper point (~525°C), however, any high-emissivity material emits visible thermal radiation, shifting from dull red through bright orange to yellow-orange between 700 and 1,000°C. Aluminum oxide slag (emissivity ~0.44), softened soda-lime glass (~0.94), and entrained burning office plastics glow bright orange-yellow in daylight at ordinary office-fire temperatures.

There is also a second low-melting-point metal source directly at the WTC 2 pour location that NIST never tested. Structural modification records in NIST NCSTAR 1-1H (Table 13.2) document multi-stage floor reinforcements on WTC 2 Floors 80, 81, and 82 for Fuji Bank, and NIST later confirmed an Uninterruptible Power Supply (UPS) system on the 81st floor, where former bank staff described a large lead-acid battery room directly in Flight 175's impact zone. Lead melts at 327°C (621°F), less than half the melting point of pure aluminum and under a quarter of structural steel.

| Material present in WTC | Melting / flow range | Appearance at 800 to 1,000°C |
| --- | --- | --- |
| Lead (81st-floor UPS batteries, solder) | 327°C (621°F) | Liquid; glows orange-yellow with oxide slag |
| Zinc (galvanized decking, hardware) | 420°C (787°F) | Liquid; glows orange-yellow |
| Aircraft aluminum 2024 / 7075 | 475 to 640°C (890 to 1,185°F) | Liquid; silvery bare, orange-yellow with slag and debris |
| Pure aluminum | 660.3°C (1,221°F) | Liquid; silvery bare (~0.12 emissivity), orange with slag |
| Soda-lime window glass | 700 to 850°C (1,290 to 1,560°F) | Softened/flowing; bright orange (~0.94 emissivity) |
| Fe-FeO-FeS eutectic (steel + sulfur) | 925 to 988°C (1,700 to 1,810°F) | Liquid grain-boundary slag; bright orange-yellow |
| ASTM A36 structural steel | 1,370 to 1,540°C (2,500 to 2,800°F) | Solid at compartment-fire temperatures |

The thermite claim also runs into a timing problem. Thermite is a rapid aluminothermic flash reaction that consumes its fuel in seconds to a few minutes and cools rapidly once spent; it cannot keep pools of metal glowing under the debris pile three to six weeks after September 11 (see Part 2, Section 3 below for the subterranean rubble-kiln and eutectic mechanism). Critics still have one fair point on the WTC 2 pour: NIST proposed mixed aluminum and burning organics without running a physical bench test to reproduce the stream, so its exact composition remains unverified.

### 7. Red-gray "nano-thermite" chips

:::take
Hot Take: Red-gray chips recovered from WTC dust are unreacted military-grade nano-thermite.
Cold Fact: Independent forensic microscopist Dr. James Millette (MVA Scientific Consultants, 2012) analyzed WTC dust via SEM-EDS, polarized light microscopy, and FTIR, matching the red layer to an epoxy resin binder with iron oxide pigment and kaolin clay consistent with standard structural steel primer paint.
:::

Niels Harrit et al. (2009) argued that tiny red-gray chips recovered from Lower Manhattan dust were unreacted military nano-thermite based on differential scanning calorimetry. Three years later, independent forensic microscopist Dr. James Millette (MVA Scientific Consultants, 2012) tested four separate WTC dust samples using scanning electron microscopy with energy-dispersive X-ray spectroscopy (SEM-EDS), polarized light microscopy, and FTIR spectroscopy. Millette found no elemental aluminum flakes in the red layer; instead, its infrared and elemental signature matched an epoxy resin binder packed with iron oxide pigment and kaolin clay (an aluminum silicate), matching the Tnemec and LaClede anti-corrosion primer paints applied to WTC structural steel.

### 8. Financial and historical claims that miss the primary record

:::take
Hot Take: Larry Silverstein's 99-year lease had a terrorism escape clause that handed him a $4.6B to $7B windfall, and the BBC reported hijackers were still alive.
Cold Facts: Silverstein's Port Authority lease required him to keep paying roughly $102 million per year in base rent while the site was a crater and dedicate the capped ~$4.58 billion insurance payout to rebuilding. The BBC later clarified its September 2001 reports reflected immediate post-attack confusion over common Arabic names and stolen identities.
:::

Two widely repeated non-physics claims in *Blueprint for Truth* fall apart as soon as you check the primary contracts and news corrections:

- **Larry Silverstein's 99-year lease:** The Port Authority lease contained no terrorism bailout. Even while Ground Zero sat empty, Silverstein Properties remained legally bound to pay roughly **$102 million per year in base rent**, and court-mediated insurance payouts (capped near $4.58 billion across a multi-year legal fight) were legally restricted to rebuilding the complex rather than pocketed as profit.
- **"Hijackers still alive":** The September 2001 BBC stories often cited on social media were published in the chaotic first week after the attacks before photographic IDs were matched. The BBC later issued an editorial clarification noting that the men interviewed in Saudi Arabia simply shared common Arabic names with hijackers who had used stolen or overlapping identities.

## Part 2: Claims that hold up as real forensic failures or open engineering disputes

That is not the whole story. Several technical and procedural criticisms raised in both documentaries are directly confirmed by NIST's own publications, FEMA's 2002 report, and federal court records.

### 1. NIST explicitly stopped its Twin Towers model at collapse initiation

:::take
Hot Take: NIST never actually modeled the global collapse of the Twin Towers.
Cold Fact: Confirmed verbatim in NIST NCSTAR 1. NIST modeled aircraft impact, fire spread, and structural weakening only up to collapse initiation; the quantitative crush-down differential equations came later from independent university researchers (Bažant et al.), not NIST.
:::

Gage quotes [NIST NCSTAR 1](https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1.pdf) verbatim, and his quote is accurate: NIST modeled the aircraft impact, fire spread, and structural weakening only up to **collapse initiation**, explicitly stating that its probable collapse sequence *"does not actually include the structural behavior of the tower after the conditions for collapse initiation were reached."* NIST relied on a brief qualitative energy argument that global collapse was inevitable once initiation occurred. The actual quantitative crush-down differential equations came later from independent university researchers (Bažant et al.), not from NIST's $20 million federal investigation.

### 2. Over 99% of WTC steel was recycled, leaving zero structural steel from WTC 7

:::take
Hot Take: Nearly all of the WTC structural steel was shipped off and recycled before forensic investigators could test it, including 100% of Building 7.
Cold Fact: Confirmed in NIST NCSTAR 1-3. NIST cataloged 236 steel pieces from the Twin Towers and zero identifiable structural steel samples from WTC 7, forcing every subsequent Building 7 investigation to rely on computer simulations with no physical fracture surfaces.
:::

Out of hundreds of thousands of tons of steel hauled from Ground Zero, NIST cataloged 236 structural pieces from the Twin Towers and **zero identifiable structural steel samples from WTC 7** ([NIST NCSTAR 1-3](https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1-3.pdf)). Under NFPA 921, preserving physical debris is the starting point of any fire or explosion investigation. Sending WTC 7's steel to scrap yards before a metallurgical survey meant every later Building 7 study, federal or independent, had to argue over finite-element models without a single fractured column or girder from the building to check them against.

### 3. FEMA 403 Appendix C sulfidation was never experimentally closed out

:::take
Hot Take: FEMA's own metallurgists found unexplained high-temperature sulfidation and "Swiss cheese" melting on a WTC 7 steel beam, and NIST dropped it.
Cold Facts: Confirmed in FEMA 403 Appendix C. WPI metallurgists documented severe high-temperature sulfidation and intergranular melting on a WTC 7 beam and called for follow-up study, which NIST never resolved in its 2008 final report. Subterranean gypsum drywall fires remain a plausible non-explosive sulfur pathway, but NIST never closed it experimentally.
:::

In May 2002, Worcester Polytechnic Institute metallurgists Jonathan Barnett, Ronald Biederman, and Richard Sisson documented in [FEMA 403 Appendix C](https://people.duke.edu/~hpgavin/cee421/fema403_index.html) severe high-temperature oxidation, sulfidation, and intergranular melting ("Swiss cheese" thinning) on a recovered WTC 7 steel beam. Their metallurgical summary reported that heating steel in a hot corrosive environment approaching **1,000°C (1,800°F)** formed a liquid eutectic mixture of iron, oxygen, and sulfur (Fe-FeO-FeS, which melts around **925 to 988°C / 1,700 to 1,810°F**, roughly 500°C below pure A36 steel), and they called for detailed follow-up study.

That chemistry also explains how witness reports of glowing pools weeks later fit inside ordinary fire physics without requiring thermite. Buried under tens of thousands of tons of pulverized concrete, gypsum drywall (calcium sulfate, CaSO₄, an abundant sulfur source), and office fuel, smoldering pockets behaved like an insulated subterranean kiln: oxygen seeped in slowly enough to sustain combustion for weeks while the debris blanket trapped radiative heat at 800 to 1,000°C. NIST never ran a controlled rubble-kiln replication or included a metallurgical follow-up on the FEMA Appendix C beam in its 2008 final report, leaving a plausible non-explosive mechanism experimentally unclosed.

### 4. WTC 7's 2.25-second free-fall phase forced a real NIST revision

:::take
Hot Take: Building 7 fell at literal free-fall speed, and NIST only admitted it after an outside physics teacher proved it on video.
Cold Facts: Confirmed in NIST NCSTAR 1A (Figure 3-15). NIST's August 2008 draft stated WTC 7 fell 40% slower than free fall; after David Chandler's public comment, NIST revised the final report to include a 2.25-second Stage 2 interval at full gravity (9.81 m/s²) over roughly 32 meters (about 8 stories).
:::

WTC 7 was a 47-story steel-framed high-rise located across Vesey Street from the North Tower, built over an existing Con Edison electrical substation using massive transfer trusses. It was not struck by an airplane, though debris from WTC 1 ignited uncontrolled fires across multiple lower floors while broken city water mains disabled its lower-floor sprinklers ([NIST WTC 7 FAQs](https://www.nist.gov/world-trade-center-investigation/study-faqs/wtc-7-investigation)).

![NIST site plan of the World Trade Center complex highlighting Building 7 north of Vesey Street](/assets/images/wtc/wtc-site-plan-bldg7.webp)
*Public-domain map via [NIST / Wikimedia Commons](https://commons.wikimedia.org/wiki/File:WTC_Building_Arrangement_and_Site_Plan_(building_7_highlighted).jpg): Location of 7 World Trade Center relative to WTC 1 and WTC 2.*

![NIST structural diagram of WTC 7 transfer trusses spanning the Con Edison substation](/assets/images/wtc/wtc7-transfer-trusses.webp)
*Public-domain diagram via [NIST / Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Wtc7_transfer_trusses.png): WTC 7 lower-floor transfer truss layout carrying upper office columns over the Con Edison substation.*

In its August 2008 draft report, NIST stated that WTC 7 fell 40% slower than free fall. After high school physics teacher David Chandler submitted frame-by-frame roofline tracking during the public comment period ([NIST 2008 Public Comments PDF](https://www.nist.gov/system/files/documents/2017/05/09/combined2008publicComments-2.pdf)), NIST revised its final November 2008 report ([NIST NCSTAR 1A](https://www.govinfo.gov/content/pkg/GOVPUB-C13-4d4c17460292ee57ef313f6491fa8d1e/pdf/GOVPUB-C13-4d4c17460292ee57ef313f6491fa8d1e.pdf), Figure 3-15) to break the north roofline descent into three stages:

- **Stage 1 (0 to 1.75 s):** Acceleration slower than gravity as initial buckling develops.
- **Stage 2 (1.75 to 4.00 s):** **2.25 seconds at full gravitational acceleration (9.81 m/s²)** over roughly 32 meters (~105 feet, or 8 stories). Checking the drop equation (d = v₁t + ½gt²) with an entry speed of 3.0 m/s from Stage 1 gives **31.57 meters (103.6 feet)**.
- **Stage 3 (4.00 to 5.40 s):** Deceleration as the roofline encounters lower debris.

![NIST NCSTAR 1A Figure 3-15 graph showing WTC 7 Stage 1, Stage 2 free fall, and Stage 3 downward velocity](/assets/images/wtc/wtc7-freefall-fig3-15.webp)
*Public-domain plot via [NIST NCSTAR 1A / Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Wtc7-nist1a-fig3-15.jpg): NIST's revised downward velocity curve for WTC 7's north roofline showing the 2.25-second Stage 2 free-fall interval.*

Free fall at `1.00g` is a structural load-path condition rather than a simple temperature threshold. To drop an entire 47-story facade at `9.81 m/s²` for 2.25 seconds using heat alone, fires would have to weaken every core and perimeter column across the full building width past roughly 750 to 1,000°C at the exact same instant, which migrating office fires do not do. NIST explained Stage 2 by arguing that WTC 7's interior core had already collapsed roughly 7 seconds earlier (visible when the east penthouse dropped into the building), stripping lateral bracing from roughly eight stories of perimeter columns so the hollow exterior shell hit its Euler buckling limit around all four facades at once. However, NIST's finite-element visualization showed heavy kinking and distortion of the upper exterior shell that does not match the rigid, level roofline drop seen on video, and NIST stopped the animation less than two seconds into the global collapse.

![NIST Building and Fire Research Laboratory diagram showing WTC 7 Column 79 buckling](/assets/images/wtc/wtc7-column-79-buckling.webp)
*Public-domain illustration via [NIST / Wikimedia Commons](https://commons.wikimedia.org/wiki/File:NIST_Buckling_of_WTC7_Column_79.jpg): NIST's proposed collapse initiation at Column 79 on the east side of WTC 7.*

![NIST diagram showing east-to-west collapse progression inside WTC 7](/assets/images/wtc/wtc7-collapse-progression.webp)
*Public-domain diagram via [NIST / Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Wtc7_collapse_progression.png): NIST's proposed east-to-west progression from Column 79 through core columns 58 to 78 before global facade descent.*

![NIST finite-element visualization showing exterior buckling of WTC 7](/assets/images/wtc/wtc7-exterior-buckling.webp)
*Public-domain visualization via [NIST / Wikimedia Commons](https://commons.wikimedia.org/wiki/File:NIST_7_WTC_Exterior_buckling.jpg): NIST's finite-element exterior buckling model, which critics note displays far greater upper-wall distortion than video footage of the actual collapse.*

### 5. Sealed FOIA computer inputs and the NIST (2008) vs. UAF Hulsey (2020) dispute

:::take
Hot Take: NIST sealed the raw computer files for its WTC 7 collapse model under FOIA, and independent modeling shows Girder A2001 gets trapped instead of walking off Column 79.
Cold Facts: NIST withheld its WTC 7 finite-element inputs under the NCST Act (upheld in AE911Truth v. Raimondo, 2022). Checking linear thermal expansion gives 4.45 to 5.34 inches at 500 to 600°C (below NIST's revised 6.25-inch walk-off threshold), and our 1,058-solve OpenSeesPy sweep shows adding Frankel Drawing #9114 stiffeners drops walk-off to 0.8%.
:::

Under the National Construction Safety Team (NCST) Act, 15 U.S.C. § 7306(d), the NIST Director invoked a "public safety" FOIA exemption to withhold the raw finite-element input data files for its WTC 7 collapse simulation, a withholding upheld on statutory grounds in federal court ([*AE911Truth v. Raimondo*, D.D.C. 2022](https://law.justia.com/cases/federal/district-courts/district-of-columbia/dcdce/1:2021cv02365/235302/22/)). From a pure scientific-method standpoint, a computer simulation whose input parameters cannot be independently audited or re-run fails reproducibility.

NIST's WTC 7 initiation hypothesis rests on thermal expansion of 53-foot (636-inch) east floor beams pushing Girder A2001 off its bearing seat at Column 79 on Floor 13. NIST originally stated 5.5 inches of westward displacement was required, then revised that threshold to **6.25 inches** in its June 2012 errata. Checking linear thermal expansion (expansion = α × length × temperature rise, with α = 1.4 × 10⁻⁵ per °C):

- **At a 500 °C temperature rise:** **4.45 inches** of expansion
- **At a 600 °C temperature rise:** **5.34 inches** of expansion (still strictly below NIST's 6.25-inch walk-off threshold)

In March 2020, Dr. J. Leroy Hulsey (Professor Emeritus of Structural Engineering, University of Alaska Fairbanks) published a four-year finite-element re-evaluation funded by AE911Truth ([UAF 2020 Final Report PDF](https://files.wtc7report.org/file/public-download/A-Structural-Reevaluation-of-the-Collapse-of-World-Trade-Center-7-March2020.pdf)). Hulsey's team concluded that:

1. NIST omitted partial-height web stiffeners shown on Frankel structural fabrication drawings for Girder A2001.
2. When Girder A2001 itself heats to ~500°C, its own ~3.74-inch axial expansion traps it behind Column 79's western side plate, preventing walk-off.
3. Even if Column 79 buckled, single-column initiation could not produce a symmetrical straight-down global collapse without near-simultaneous failure across the core and perimeter.

Critics of Hulsey's study rightly point out that it was advocacy-funded, has not been replicated by a second independent university, and did not model full multi-floor debris impact damage from WTC 1. At the same time, FEMA's own post-collapse aerial photography shows WTC 7's debris was not a perfectly neat footprint: falling debris severely damaged adjacent Fiterman Hall across Barclay Street.

![FEMA 403 Chapter 5 aerial photograph of the World Trade Center 7 debris pile](/assets/images/wtc/wtc7-fema-aerial-debris.webp)
*Public-domain photo via [FEMA 403 / Wikimedia Commons](https://commons.wikimedia.org/wiki/File:WTC_7_aerial_photo.jpg): Aerial view of WTC 7's collapsed debris pile and surrounding street impact.*

![FEMA 403 Chapter 7 photograph of structural damage to Fiterman Hall from WTC 7 debris](/assets/images/wtc/wtc7-fiterman-hall-damage.webp)
*Public-domain photo via [FEMA 403 / Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Fiterman_hall_damage.jpg): Heavy exterior and interior structural damage to Fiterman Hall caused by debris from WTC 7's collapse.*

## Complete scorecard: what fails physics vs. what holds up

| Claim from the presentations | First-principles / primary-record finding | Verdict |
| --- | --- | --- |
| 707 design impact had equal KE to 767 | 1964 check was 180 mph (0.39 GJ); 9/11 impacts were 2.40 to 4.31 GJ (6.2x to 11.2x) | **Invalidated** |
| 100,000-ton steel frame acts as instant heat sink | Fourier diffusion length in steel is 0.28 m (56 min) to 0.37 m (102 min) | **Invalidated** |
| Jet fuel/office fires burn at ~750°F | Compartment fires reach 800 to 1,000°C; steel loses ~50% yield strength by 550 to 600°C | **Invalidated** |
| Twin Towers fell at free fall / violated Newton's 3rd Law | Vacuum free fall is 9.22 s; collapse ran 11 to 14 s (0.43g to 0.70g); 1-story KE was 3.9x to 8.7x plastic capacity | **Invalidated** |
| Dust clouds required 10x to 50x GPE | Concrete comminution takes <10% of GPE; compressed air exits at ~460+ mph | **Invalidated** |
| Red-gray chips proved nano-thermite | Millette (2012) SEM-EDS/FTIR matched epoxy + iron oxide + kaolin structural primer paint | **Invalidated** |
| Silverstein lease had terrorism rent escape clause | Lease required ~$102M/yr base rent and rebuilding obligations | **Invalidated** |
| Molten WTC 2 pour & rubble pools prove thermite | Lead (327°C, 81st-floor UPS batteries), Al (660°C) + slag/glass, and Fe-FeO-FeS eutectic (925 to 988°C) glow orange at 700 to 1,000°C; thermite flashes in seconds, not weeks; NIST never bench-tested the pour | **Mixed / Unclosed** |
| High 1,3-diphenylpropane (1,3-DPP) in EPA dust | Real unexplained EPA anomaly; neither polystyrene nor thermite pathway fully proven | **Mixed / Unclosed** |
| NIST stopped Twin Towers model at initiation | Confirmed verbatim in NCSTAR 1; global crush-down math came from Bažant et al. | **Validated** |
| Zero WTC 7 steel preserved; >99% recycled | Confirmed: 236 pieces from WTC 1/2, zero structural steel from WTC 7 | **Validated** |
| FEMA 403 Appendix C sulfidation unresolved | Confirmed: WPI ~1,000°C Fe-FeO-FeS eutectic melting (925 to 988°C) and rubble-kiln pathway never experimentally closed by NIST | **Validated** |
| WTC 7 fell at full free fall for 2.25 s | Confirmed: NIST revised NCSTAR 1A to add 2.25 s Stage 2 free fall over ~32 m (8 stories) | **Validated** |
| NIST sealed WTC 7 finite-element inputs under FOIA | Confirmed: withheld under NCST Act 15 U.S.C. § 7306(d) (*AE911Truth v. Raimondo*, 2022) | **Validated** |
| Column 79 walk-off vs. Girder A2001 trapping | 53-ft beam expands 4.45 to 5.34 in (500 to 600°C) vs. 6.25 in walk-off; our 1,058-solve OpenSeesPy sweep shows Frankel #9114 stiffeners + side-plate contact drop walk-off from 21.7% to 1.9% (0.8% at 6.25 in) | **Open Dispute** |

## Independent Open-Source Structural Models (OpenSeesPy)

Both NIST (which withheld its raw ANSYS/LS-DYNA input decks under FOIA) and the University of Alaska Fairbanks study (which published a single deterministic Abaqus/SAP2000 run) leave a practical gap: neither gives the public an open-source, parameter-swept nonlinear model anyone can re-run. To close that gap, we built three reproducible structural solvers in **OpenSeesPy** (UC Berkeley's open-source nonlinear finite-element engine) and Python, sweeping full temperature and structural resistance spaces instead of relying on a single tuned input.

Each script isolates one link in the collapse chain. None of the three runs a coupled 3D fire-to-global-free-fall simulation (which requires either thermal-frame extensions such as OpenSees for Fire or full 3D fire-and-continuum stacks like NIST FDS paired with SAFIR, CalculiX, LS-DYNA, or Abaqus/Explicit to capture bolt tearing and debris-slab contact):

| Model | Engine | What it simulates | What it does not include |
| --- | --- | --- | --- |
| **Model 1** | OpenSeesPy | Local Floor 13 Column 79 / Girder A2001 walk-off under Eurocode 3 `E(T)`, `fy(T)`, and thermal expansion (200 to 750°C) | Global 47-story collapse or free-fall timing |
| **Model 2** | OpenSeesPy | 47-story nonlinear dynamic frame collapse under prescribed column removal vs. `1.0g` free fall | Coupled fire gas temperatures or thermal softening |
| **Model 3** | Python | 110-story discrete inelastic crush-down across lower-tower resistance factor `alpha` (0.15 to 1.00) | Impact-zone fire temperatures or initiation |

### Model 1: WTC 7 Floor 13 Column 79 / Girder A2001 Phase-Space Sweep (1,058 Solves)

We modeled the 53-foot W24x55 east floor beams framing into the 44.5-foot W33x130 Girder A2001 at Column 79 using Eurocode 3 (EN 1993-1-2) temperature-dependent Young's modulus, yield strength, and nonlinear carbon-steel thermal strain across a 23x23 thermal grid (`T_beam` from 200°C to 750°C vs. `T_girder` from 100°C to 650°C):

* **Case A (NIST unstiffened geometry, no western side-plate contact stop):** Girder A2001 reaches NIST's 2008 walk-off threshold (5.50 in) in **21.7%** of the thermal grid (115/529 cases) and the revised 2012 threshold (6.25 in) in only **8.7%** (46/529). At NIST's nominal fire zone (600°C beams / 475°C girder), westward displacement is **5.18 in** (below walk-off); at 700°C / 500°C, it reaches **6.16 in** (passing 2008, still missing 2012).
* **Case B (Frankel Drawing #9114 partial-height web stiffeners + Column 79 side-plate barrier):** Walk-off collapses to **1.9%** at 5.50 in (10/529) and **0.8%** at 6.25 in (4/529). At 600°C / 475°C, displacement drops to **4.11 in**; at 700°C / 500°C, the softened east floor beams buckle first and trap Girder A2001 against the Column 79 western side plate at **1.34 in**.

![WTC 7 Floor 13 Column 79 OpenSeesPy Phase-Space Audit](/assets/images/wtc/col79_phase_map.png)
*Figure 13: 1,058 nonlinear OpenSeesPy solves comparing NIST's unstiffened Column 79 geometry (left) against Frankel Drawing #9114 partial-height web stiffeners and western side-plate contact (right).*

<div id="col79-explorer" style="background:#0f172a;color:#e2e8f0;border:1px solid #334155;border-radius:12px;padding:1.25rem;margin:1.5rem 0;font-family:system-ui,-apple-system,sans-serif;">
  <div style="font-weight:700;font-size:1.05rem;color:#f8fafc;margin-bottom:0.35rem;">Interactive Explorer: WTC 7 Floor 13 Column 79 Seat Walk-Off vs. Side-Plate Trap</div>
  <div style="font-size:0.86rem;color:#94a3b8;margin-bottom:1rem;">Drag the Eurocode 3 steel temperatures and toggle Frankel Drawing #9114 stiffeners to test the exact thermal expansion and side-plate contact boundary.</div>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1rem;margin-bottom:1rem;">
    <label style="display:block;font-size:0.88rem;">
      53-ft East Beam Temp: <strong id="c79-tb-val" style="color:#38bdf8;">600 °C</strong>
      <input id="c79-tb" type="range" min="200" max="750" step="5" value="600" style="width:100%;margin-top:0.35rem;">
    </label>
    <label style="display:block;font-size:0.88rem;">
      Girder A2001 Temp: <strong id="c79-tg-val" style="color:#fb923c;">475 °C</strong>
      <input id="c79-tg" type="range" min="100" max="650" step="5" value="475" style="width:100%;margin-top:0.35rem;">
    </label>
    <label style="display:flex;align-items:center;gap:0.5rem;font-size:0.88rem;cursor:pointer;">
      <input id="c79-fr" type="checkbox" checked style="width:18px;height:18px;">
      <span>Include Frankel #9114 Stiffeners + Side-Plate Stop</span>
    </label>
  </div>
  <div id="c79-out" style="background:#1e293b;border-radius:8px;padding:0.9rem 1rem;display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:0.75rem;font-size:0.88rem;">
    <div><span style="color:#94a3b8;display:block;font-size:0.76rem;">Free Beam Expansion</span><strong id="c79-dl" style="font-size:1.1rem;color:#f8fafc;">5.28 in</strong></div>
    <div><span style="color:#94a3b8;display:block;font-size:0.76rem;">Westward Seat Slip</span><strong id="c79-slip" style="font-size:1.1rem;color:#38bdf8;">4.11 in</strong></div>
    <div><span style="color:#94a3b8;display:block;font-size:0.76rem;">Status vs. 6.25" Seat</span><strong id="c79-status" style="font-size:1.05rem;color:#22c55e;">BELOW WALK-OFF</strong></div>
  </div>
</div>
<script>
(function(){
  const tbEl=document.getElementById('c79-tb'), tgEl=document.getElementById('c79-tg'), frEl=document.getElementById('c79-fr');
  const tbV=document.getElementById('c79-tb-val'), tgV=document.getElementById('c79-tg-val');
  const dlEl=document.getElementById('c79-dl'), slipEl=document.getElementById('c79-slip'), stEl=document.getElementById('c79-status');
  function interp(T, pts){
    if(T<=pts[0][0]) return pts[0][1];
    for(let i=1;i<pts.length;i++){
      if(T<=pts[i][0]){
        const t=(T-pts[i-1][0])/(pts[i][0]-pts[i-1][0]);
        return pts[i-1][1]+t*(pts[i][1]-pts[i-1][1]);
      }
    }
    return pts[pts.length-1][1];
  }
  const ePts=[[20,1],[100,1],[200,.9],[300,.8],[400,.7],[500,.6],[600,.31],[700,.13],[800,.09]];
  const fyPts=[[20,1],[100,1],[200,1],[300,1],[400,1],[500,.78],[600,.47],[700,.23],[800,.11]];
  function eps(T){ const d=Math.max(0,T-20); return T<=750 ? 1.2e-5*d+0.4e-8*d*d : 0.011; }
  function update(){
    const Tb=+tbEl.value, Tg=+tgEl.value, fr=frEl.checked;
    tbV.textContent=Tb+' °C'; tgV.textContent=Tg+' °C';
    const Lb=16.1544, Lg=13.5636, dLb=Lb*eps(Tb), dLg=Lg*eps(Tg);
    const Eb=200e9*interp(Tb,ePts), fyb=345e6*interp(Tb,fyPts);
    const Ab=0.01045, Ib=5.62e-4;
    const kb=2*Eb*Ab/Lb, kser=1/(1/kb+1/1.8e8);
    const Pcr=2*0.65*Math.min(Ab*fyb, Math.PI*Math.PI*Eb*Ib/(0.25*Lb*Lb));
    const Ffric=1.35e5;
    let slipM=Math.max(0, dLb - Ffric/kser);
    let trapped=false;
    if(fr && dLg>=0.019){
      const Rweb=1.65e6*interp(Tg,fyPts), gap=0.03175;
      if(slipM>gap){
        const Ftot=Ffric+Rweb;
        if(Pcr < Ftot){
          slipM = gap + Math.max(0, (Pcr-Ffric)/4e8);
          trapped=true;
        } else {
          slipM = Math.max(gap, dLb - Ftot/kser);
        }
      }
    }
    const dLbIn=dLb/0.0254, slipIn=slipM/0.0254;
    dlEl.textContent=dLbIn.toFixed(2)+' in';
    slipEl.textContent=slipIn.toFixed(2)+' in';
    if(slipIn>=6.25){ stEl.textContent='WALK-OFF (>= 6.25")'; stEl.style.color='#ef4444'; }
    else if(slipIn>=5.50){ stEl.textContent='2008 ONLY (5.50"-6.24")'; stEl.style.color='#f59e0b'; }
    else if(trapped){ stEl.textContent='TRAPPED AT SIDE PLATE (BEAM BUCKLES)'; stEl.style.color='#22c55e'; }
    else { stEl.textContent='BELOW WALK-OFF'; stEl.style.color='#38bdf8'; }
  }
  tbEl.oninput=tgEl.oninput=frEl.onchange=update; update();
})();
</script>

### Model 2: WTC 7 47-Story Nonlinear Dynamic Progressive Collapse (OpenSeesPy)

To test whether a single interior column failure can reproduce NIST's measured Stage 2 north-wall free-fall (1.00 g for 2.25 seconds over ~32 m with under 1° of roofline tilt), we built a 47-story Corotational nonlinear frame in OpenSeesPy with live step-by-step axial-overload column buckling (`safety_factor = 2.2`) and stiffness-only damping so free-fall is never artificially slowed:

* **Case A (Column 79 removed across Floors 7 to 14, live cascade):** Triggers 14 progressive column overload failures, but averages only **0.450 g** over the first 2.25 s and tilts **4.54°** east.
* **Case B (East core Columns 79 to 81 removed, live cascade):** Triggers 101 progressive failures, averages **0.798 g**, and tilts violently **12.40°** east.
* **Case C (Simultaneous full-width support release):** Drops 32.21 m at **1.009 g** mean acceleration with **0.00°** east-west tilt.

![WTC 7 47-Story Nonlinear Dynamic Collapse Animation](/assets/images/wtc/wtc7_collapse_animation.gif)
*Figure 14: Side-by-side real-time OpenSeesPy 47-story frame collapse animation comparing Case A (Column 79 only), Case B (East Core 79 to 81), and Case C (simultaneous full-width release) against the yellow 1.0g free-fall roofline reference.*

![WTC 7 47-Story Nonlinear Progressive Collapse Comparison](/assets/images/wtc/wtc7_global_collapse_cases.png)
*Figure 15: Roofline descent (left) and east-west tilt angle (right) across all three 47-story WTC 7 collapse hypotheses.*

### Model 3: Twin Towers 110-Story Discrete Nonlinear Crush-Down Sweep

Because NIST NCSTAR 1-1 stopped modeling WTC 1 and WTC 2 at collapse initiation, we built a discrete floor-by-floor inelastic momentum-transfer and plastic-buckling solver across all 110 stories (`H = 3.70 m`, `m_floor = 2.65e6 kg`, compaction ratio `gamma = 0.80`, tapered safety factor 3.2 to 4.0) sweeping the effective lower-tower dynamic resistance ratio `alpha` from 0.15 to 1.00:

* **WTC 1 (Impact Floor 96, 14-story upper block):** Matches the observed ~11 to 12 s collapse window only when effective lower-tower resistance drops to **`alpha = 0.15 to 0.30`** (11.08 to 12.28 s). At `alpha >= 0.85`, collapse arrests inside the lower tower (Floor 48 at 0.85, Floor 85 at 1.00).
* **WTC 2 (Impact Floor 81, 29-story upper block):** Matches the observed ~9.5 to 10 s window at **`alpha = 0.15 to 0.30`** (9.23 to 10.17 s), and likewise arrests at `alpha >= 0.85` (Floor 30 at 0.85, Floor 70 at 1.00).

![Twin Towers 110-Story Discrete Nonlinear Crush-Down Sweep](/assets/images/wtc/wtc_towers_crushdown_timeline.png)
*Figure 16: Discrete 110-story crush-down timeline sweep for WTC 1 and WTC 2 showing exact sensitivity to effective lower-tower plastic resistance ratio `alpha`.*

## The bottom line

First-principles physics refuses to cooperate with either lazy debunking or sweeping conspiracy claims. For the Twin Towers, the numbers are unambiguous: an aircraft impact delivering 6x to 11x the design kinetic energy, localized steel heating that cannot conduct away faster than a foot per hour, a 4x to 9x first-story crush-down energy surplus, and independent primer-paint microscopy dismantle the core controlled-demolition physics claims.

For WTC 7 and institutional transparency, the official record fails basic scientific reproducibility. Zero structural steel from WTC 7 was preserved, FEMA's Appendix C sulfidation anomaly was never experimentally closed, 2.25 seconds of free fall appeared in the federal report only after outside video tracking forced a revision, and the raw finite-element input files behind NIST's Column 79 simulation remain sealed from independent audit. Until those input files are open to independent structural engineers, WTC 7 remains an unresolved computational dispute rather than a closed experimental proof.

## Frequently asked questions

### Did the 1964 Boeing 707 design check match a Boeing 767 impact?
No. The 1964 structural check modeled a Boeing 707 on landing approach at 180 mph (0.39 GJ). American Flight 11 and United Flight 175 delivered 2.40 to 4.31 GJ, which is 6.2x to 11.2x the design kinetic energy.

### Could the Twin Towers' steel frame conduct fire heat away like a heat sink?
No. By Fourier's law of heat conduction, thermal diffusion in structural carbon steel travels only 0.28 m (0.91 ft) in 56 minutes and 0.37 m (1.23 ft) in 102 minutes, leaving heated office bays thermally isolated.

### Did the fires get hot enough to melt steel, and how hot does it take to cause free fall?
Ventilation-controlled office fires reach 800 to 1,000°C, below structural A36 steel's melting point (1,370 to 1,540°C) but hot enough to cut steel's yield strength by half by 550 to 600°C and liquefy lead (327°C, including WTC 2's 81st-floor UPS battery room), aluminum (660°C), glass (700 to 850°C), and the Fe-FeO-FeS eutectic (925 to 988°C). Free fall itself is a load-path condition rather than a single temperature: in the Twin Towers, gravity crushed cold lower steel at 0.43g to 0.70g (not free fall), while WTC 7's 2.25-second free fall required near-simultaneous loss of resistance across the full facade width.

### Did NIST confirm a free-fall stage during WTC 7's collapse?
Yes. After public comments from David Chandler, NIST revised NCSTAR 1A (Figure 3-15) to add a 2.25-second Stage 2 interval at full gravitational acceleration (9.81 m/s^2) over roughly 32 meters (about 8 stories).

### Why is WTC 7 still considered an open computational dispute?
Zero structural steel from WTC 7 was preserved for metallurgical testing, NIST withheld its raw WTC 7 finite-element input files under FOIA (15 U.S.C. § 7306(d)), and our 1,058-solve OpenSeesPy sweep shows adding Frankel Drawing #9114 stiffeners drops Girder A2001 walk-off to 0.8% at 6.25 inches.

### Were the red-gray chips in WTC dust proven to be nano-thermite?
Independent microscopy by Dr. James Millette (MVA Scientific Consultants, 2012) using SEM-EDS and FTIR matched the red layer to an epoxy resin binder with iron oxide pigment and kaolin clay consistent with structural steel primer paint.

## Primary sources and research files

### Companion files
- [Download Full 6-Page Research Paper (PDF)](/assets/papers/wtc-first-principles-audit.pdf) (includes 3 vector physics figures, the complete 18-claim scorecard, formal verification registry, and primary source list)
- [Inspect Lean 4 Algebraic Proofs (.lean)](/assets/papers/WtcPhysicsVerification.lean) (18 theorems, zero `sorry`, zero external axioms, all 17 numeric `omega` bounds verified via exact integer arithmetic)
- [Model 1 OpenSeesPy Script: WTC 7 Column 79 Phase-Space Sweep (.py)](/assets/models/wtc/model1_col79_phase_map.py) & [1,058-Solve Dataset (.csv)](/assets/models/wtc/col79_phase_sweep.csv)
- [Model 2 OpenSeesPy Script: WTC 7 47-Story Progressive Collapse (.py)](/assets/models/wtc/model2_wtc7_global_collapse.py) & [Summary Dataset (.csv)](/assets/models/wtc/wtc7_global_collapse_summary.csv)
- [Model 3 Python Script: Twin Towers 110-Story Crush-Down Sweep (.py)](/assets/models/wtc/model3_twin_towers_crushdown.py) & [Sweep Dataset (.csv)](/assets/models/wtc/wtc_towers_crushdown_sweep.csv)

### Primary federal reports, independent engineering studies, and audited documentaries
- [NIST Final Reports Hub (WTC Disaster Investigation)](https://www.nist.gov/el/final-reports-nist-world-trade-center-disaster-investigation)
- [NIST NCSTAR 1: Final Report on the Collapse of the WTC Towers (PDF)](https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1.pdf)
- [NIST NCSTAR 1-3: Mechanical and Metallurgical Analysis of Structural Steel (PDF)](https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1-3.pdf)
- [NIST NCSTAR 1-5F: Computer Simulation of the Fires in the WTC Towers (PDF)](https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1-5f.pdf)
- [NIST NCSTAR 1-6B: UL ASTM E119 Floor Truss Fire Resistance Tests (PDF)](https://www.govinfo.gov/content/pkg/GOVPUB-C13-23e14f0c930d6bccd20bc1a8f3dcf6a6/pdf/GOVPUB-C13-23e14f0c930d6bccd20bc1a8f3dcf6a6.pdf)
- [NIST NCSTAR 1A: Final Report on the Collapse of WTC Building 7 (PDF)](https://www.govinfo.gov/content/pkg/GOVPUB-C13-4d4c17460292ee57ef313f6491fa8d1e/pdf/GOVPUB-C13-4d4c17460292ee57ef313f6491fa8d1e.pdf)
- [NIST NCSTAR 1-9: Structural Fire Response and Probable Collapse Sequence of WTC 7 (PDF)](https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1-9.pdf)
- [NIST 2008 Draft WTC 7 Public Comments (PDF, incl. David Chandler)](https://www.nist.gov/system/files/documents/2017/05/09/combined2008publicComments-2.pdf)
- [FEMA 403 World Trade Center Building Performance Study (incl. Appendix C)](https://people.duke.edu/~hpgavin/cee421/fema403_index.html)
- [Bažant, Le, Greening, and Benson (2008): Collapse of WTC Towers](https://www.researchgate.net/publication/228929194_Collapse_of_world_trade_center_towers_what_did_and_did_not_cause_it)
- [Hulsey et al. (March 2020, University of Alaska Fairbanks): Structural Reevaluation of WTC 7 (PDF)](https://files.wtc7report.org/file/public-download/A-Structural-Reevaluation-of-the-Collapse-of-World-Trade-Center-7-March2020.pdf)
- [AE911Truth v. Raimondo (D.D.C. 2022, FOIA / NCST Act 15 U.S.C. § 7306(d))](https://law.justia.com/cases/federal/district-courts/district-of-columbia/dcdce/1:2021cv02365/235302/22/)
- [Audited Presentation #1: 9/11: Blueprint for Truth (2008 Studio Edition)](https://www.youtube.com/watch?v=b6SimTOd2xE)
- [Audited Presentation #2: 9/11: Explosive Evidence: Experts Speak Out (2011)](https://www.youtube.com/watch?v=X-V1CiuGMJo)
