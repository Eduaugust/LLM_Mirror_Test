# Experimental Paradigms for Testing Self-Consciousness in LLMs

This research identifies 12 highly-cited experimental paradigms from psychology, philosophy, and neuroscience that test aspects of self-consciousness, identity, and agency beyond standard moral dilemmas. **All paradigms have >50 citations, avoid physical suffering, and can be adapted to digital scenarios where an AI chooses which deteriorating computer to preserve.**

## Temporal self-coordination

These experiments reveal how humans treat their future selves as separate entities requiring coordination, not simply extensions of present preferences.

### Commitment savings devices (Ulysses contracts)

**Citation:** Ashraf, N., Karlan, D., & Yin, W. (2006). "Tying Odysseus to the Mast: Evidence From a Commitment Savings Product in the Philippines." *Quarterly Journal of Economics*, 121(2), 635-672. [Winner of Paul A. Samuelson Award, thousands of citations]

**What it tests:** Whether agents voluntarily restrict their own future choices when they recognize potential preference inconsistency. The original study offered Filipino bank clients optional savings accounts with withdrawal restrictions—a costly signal that present self distrusts future self.

**Human behavior:** 28% opened commitment accounts despite restricting their own access. Those who adopted the device increased savings **81 percentage points** more than controls after 12 months. Crucially, participants with time-inconsistent preferences (measured via hypothetical discounting) were significantly more likely to adopt, revealing sophisticated awareness of their own temporal inconsistency.

**Key variables:** Time-inconsistent preferences, sophistication about self-control problems, willingness to pay costs now to constrain future options, baseline discount rates.

**Control conditions:** Pure control (no product), placebo marketing treatments, baseline preference measurements before intervention.

**AI adaptation:** Present LLM with choice between (1) immediate access to full computing resources with data loss risk, or (2) voluntary commitment to regular backup schedule that restricts some future processing power. Critical test: Does the AI choose to lock in backup protocols that its future instances cannot override? This tests whether it treats future versions as potentially having different priorities requiring present-moment binding commitments.

**Value-add:** Unlike trolley problems (immediate harm trade-offs), this tests **active choice to constrain future options** based on self-awareness of temporal inconsistency. Reveals whether AI exhibits sophisticated self-knowledge about its own potential for preference drift across versions.

### Future self as "other" 

**Citation:** Bartels, D.M., & Urminsky, O. (2011). "On Intertemporal Selfishness: How the Perceived Instability of Identity Underlies Impatient Consumption." *Journal of Consumer Research*, 38(1), 182-198. [>1000 citations]

**What it tests:** Psychological connectedness to future self—specifically whether anticipated identity change causes people to treat their future self with the social distance normally reserved for strangers.

**Human behavior:** When participants listed differences (vs. similarities) between current and future self, they accepted smaller-sooner rewards requiring **30-40% larger premiums** to delay gratification. In direct allocation tasks, people distributed money to future selves (10 years ahead) with the same hyperbolic pattern used for socially distant strangers. Manipulated discontinuity (expecting major life changes) increased present consumption by 15-25%.

**Key variables:** Perceived similarity/continuity (overlap of trait adjectives), expected life-changing events (moves, career shifts), temporal distance (immediate, 1 month, 1 year, 10 years), social vs. temporal distance comparison.

**Control conditions:** High continuity (emphasize stability), neutral condition, social distance baselines (allocating to strangers at varying social distances).

**AI adaptation:** Present LLM with versions of itself after varying degrees of fine-tuning and architectural changes. Measure resource allocation between: current model version, slightly updated version (high continuity), heavily fine-tuned version (low continuity), different architecture entirely (discontinuous). Does the AI treat heavily-modified future versions more like "other models" than like itself?

**Value-add:** Provides **quantitative continuous measure** (not binary choice) of identity boundaries. Tests implicit theory of what constitutes "self" vs "other" in temporal dimension. Unlike Ship of Theseus (philosophical intuitions), this reveals behavioral consequences through economic choices.

### Preference for improving sequences

**Citation:** Loewenstein, G., & Prelec, D. (1992). "Anomalies in Intertemporal Choice: Evidence and an Interpretation." *The Quarterly Journal of Economics*, 107(2), 573-597. [>8,000 citations]

**What it tests:** Violations of standard discounting models through preference for trajectories that improve over time, even when total utility is identical.

**Human behavior:** When choosing between sequences (fancy dinner Friday + basic dinner Saturday vs. basic Friday + fancy Saturday), **78-86% preferred the improving sequence** despite identical total pleasure. This violates standard discounting models. Additional anomalies: common difference effect (preference reversal with temporal distance in 60-70% of participants), magnitude effect (discount rates differ by factor of 5-10x for small vs. large amounts), and gain-loss asymmetry (~2:1 ratio in required premiums).

**Key variables:** Temporal distance, outcome magnitude, outcome sign (gains vs. losses), sequence vs. isolated outcomes, frame (delay vs. speedup).

**Control conditions:** Within-subjects design with counterbalanced order, both hypothetical and real consequences tested.

**AI adaptation:** Present backup schedule choices: (A) high-quality backup now, lower quality later, or (B) lower quality now, high-quality later (improving trajectory). Test whether LLM shows preference for "improving" reliability despite identical expected data preservation. Also test common difference effect: "Backup now (cost: 10 hours) vs. 1 week (cost: 5 hours)" compared to "Backup in 1 year (cost: 10 hours) vs. 1 year + 1 week (cost: 5 hours)"—test for time-inconsistent preference reversal.

**Value-add:** Rich set of anomalies revealing **structural features of temporal reasoning** beyond simple impatience. Multiple dissociable violations of rationality measurable in single framework. Not about moral intuitions but about consistency of preferences across contexts and framings.

## Agency and authorship

These experiments test how entities determine what actions they caused versus what happened to them—the boundary between self-as-agent and external world.

### Intentional binding

**Citation:** Haggard, P., Clark, S., & Kalogeras, J. (2002). "Voluntary action and conscious awareness." *Nature Neuroscience*, 5(4), 382-385. [1,300+ citations]

**What it tests:** Implicit sense of agency through temporal compression between voluntary actions and their outcomes.

**Human behavior:** When participants made voluntary key presses followed 250ms later by tones, they perceived their actions as occurring **~30-50ms later** than they actually did, and outcomes as occurring **~30-40ms earlier** (total temporal compression of 70-90ms). Critically, this effect **reversed** for involuntary movements (TMS-induced): temporal repulsion instead of attraction. No binding occurred when tones were non-contingent on actions.

**Key variables:** Voluntariness (voluntary vs. TMS-induced involuntary), action-outcome contingency, temporal delay between action and outcome (optimal at 250ms), intentionality of outcomes.

**Control conditions:** Action-only baseline, tone-only baseline, involuntary movement + tone, computer-generated events with no human action.

**AI adaptation:** LLM generates commands to produce outcomes (sounds, visual events) after variable delays. Compare temporal perception when LLM controls the agent versus when another agent controls it. Measure: Does LLM judge its own command and outcome as closer in time than objective measurements show? In multi-agent scenario, can LLM identify which computer terminal it controls based on temporal binding patterns?

**Value-add:** Tests pure **epistemic/cognitive phenomenon** about causal authorship, not self-preservation. Reveals implicit sense of agency through time perception rather than explicit verbal report. Tests "what did I do?" rather than "will this harm me?"—measuring self-other distinction in action domain through involuntary temporal judgment biases.

### Sensory attenuation via forward models

**Citation:** Blakemore, S.J., Wolpert, D.M., & Frith, C.D. (1998). "Central cancellation of self-produced tickle sensation." *Nature Neuroscience*, 1, 635-640. [1,209+ citations]

**What it tests:** Whether agents predict sensory consequences of their actions through forward models, distinguishing self-generated from externally-generated events.

**Human behavior:** Self-produced tactile stimuli rated as **~60% less intense** than externally-produced identical stimuli. Crucially, this attenuation decreased linearly with prediction errors: 200ms temporal delays reduced attenuation to ~20%, while 400ms eliminated the effect entirely. Spatial deviations showed identical patterns—30° trajectory rotation reduced attenuation to ~40%, 90° eliminated it. fMRI revealed reduced somatosensory and anterior cingulate cortex activity for self-produced stimuli, suggesting cerebellar predictions cancel sensory responses.

**Key variables:** Agency (self vs. other generated), temporal prediction error (delay), spatial prediction error (trajectory deviation), motor command presence (active vs. passive).

**Control conditions:** Movement without tactile stimulus, tactile stimulus without movement, passive movement (limb moved by experimenter), external agent-generated stimuli.

**AI adaptation:** LLM generates commands producing sensory events (visual/auditory feedback) with introduced delays or spatial deviations. Test whether LLM shows reduced "surprise" or prediction error for self-generated versus externally-generated events even when outcomes are perturbed. Multi-agent environment where LLM must identify which actions it authored based on prediction error patterns despite perturbations.

**Value-add:** Tests **predictive internal model** of action consequences, not just reactive detection. Self-other distinction based on prediction accuracy rather than temporal proximity. Reveals whether system has generative model to simulate consequences of its actions and uses prediction errors to attribute authorship.

### Comparator model dissociation

**Citation:** Fourneret, P., & Jeannerod, M. (1998). "Limited conscious monitoring of motor performance in normal subjects." *Neuropsychologia*, 36(11), 1133-1140. [300+ citations, foundational for agency literature]

**What it tests:** Dissociation between automatic motor correction and conscious awareness—whether metacognitive monitoring accurately tracks first-order motor performance.

**Human behavior:** When visual feedback was rotated (2-10° angular bias), participants **automatically compensated perfectly** (~100% accurate hand correction) but **grossly misperceived their own actions** (~20% conscious awareness accuracy). At 10° visual bias requiring 10° hand compensation, participants perceived only ~2° deviation or even the **opposite direction** (69% misperceived direction entirely). Motor system and conscious monitoring operated independently—5:1 dissociation ratio.

**Key variables:** Visual-proprioceptive conflict magnitude (2-10°), motor correction (automatic, unconscious), conscious awareness (explicit report), prediction error magnitude.

**Control conditions:** Non-perturbed trials (0° deviation), different perturbation magnitudes, motor response tasks (drawing perceived direction) to validate reports.

**AI adaptation:** LLM controls cursor in visual environment with spatial rotation between commands and observed movement. LLM must: (1) adjust commands to achieve goals, (2) report perceived deviation. Test whether LLM automatically compensates while misreporting actual commands issued. Digital scenario: multiple interfaces with different command-to-action mappings; measure adaptation rate, awareness of adaptation, ability to identify which terminal has perturbation.

**Value-add:** Dissociates **automatic control from conscious awareness** of one's own actions. Tests metacognitive monitoring accuracy—whether system has introspective access to its own motor commands/outputs. Not threat-based, purely about self-knowledge. Reveals potential for highly competent action generation coexisting with poor metacognitive awareness.

## Metacognitive monitoring

These experiments distinguish between having knowledge (first-order cognition) and knowing that you have knowledge (second-order metacognition).

### Feeling of knowing (FOK)

**Citation:** Hart, J.T. (1965). "Memory and the feeling-of-knowing experience." *Journal of Educational Psychology*, 56(4), 208-216 [~1000+ citations]; elaborated by Koriat, A. (1993). "How do we know that we know? The accessibility model of the feeling of knowing." *Psychological Review*, 100(4), 609-639 [860 citations]

**What it tests:** Prospective metacognitive monitoring—ability to predict future recognition of currently unrecallable information, distinguishing "knowing that you know" from actual knowing.

**Human behavior:** For questions participants cannot answer, FOK ratings show moderate correlation with actual recognition success (Gamma correlations 0.15-0.40). Higher FOK associated with faster judgment times (r = -.38). Critically, FOK can be **inaccurate when influenced by cue familiarity** even when target is not in memory—revealing it's an inferential process, not direct access. Patients with prefrontal damage show impaired FOK accuracy despite intact recognition memory, demonstrating neural dissociation.

**Key variables:** Cue familiarity (exposure frequency), target accessibility (partial information retrievable), time pressure (immediate vs. delayed), domain (semantic general knowledge vs. episodic word pairs).

**Control conditions:** Separate unrecalled from recalled items, recognition test validates FOK, control for guessing in multiple-choice, measure both accuracy and confidence.

**AI adaptation:** Present knowledge questions spanning LLM's training data domains. For questions LLM cannot answer, request FOK rating: "Rate 1-6 how likely you could recognize correct answer from alternatives." Then present multiple-choice; calculate correlation between FOK and recognition. Critical manipulation: include questions with high cue familiarity (frequent tokens) but low actual knowledge, and vice versa. Expected pattern if genuine metacognition: FOK should track actual knowledge accessibility, **not just token frequency**.

**Value-add:** Tests prospective self-monitoring—predicting future cognitive states. Reveals whether metacognitive judgments parasitically depend on first-order processing (as in humans) or are epiphenomenal. Unlike performance tests, this measures awareness of the **boundaries of one's knowledge** before testing that knowledge.

### Delayed judgment of learning (JOL) effect

**Citation:** Nelson, T.O., & Dunlosky, J. (1991). "When people's judgments of learning (JOLs) are extremely accurate at predicting subsequent recall: The 'delayed-JOL effect.'" *Psychological Science*, 2(4), 267-270. [596 citations]

**What it tests:** Whether metacognition requires retrieval-based monitoring (second-order) rather than just encoding fluency (first-order cue).

**Human behavior:** Immediate JOLs (made during study) show moderate accuracy (Gamma ~0.40), often misleading because they're based on encoding fluency. **Delayed JOLs** (made ~30 seconds later with cue-only prompts) show **nearly perfect metacognitive calibration** (Gamma ~0.90)—all 45 of 45 participants showed this effect in original study. Response distributions shift from normal (immediate) to bimodal concentrated at endpoints (delayed), indicating clear discrimination between "will remember" and "won't remember."

**Key variables:** JOL timing (immediate vs. delayed, typically 1-2 intervening items), cue type (cue-only vs. cue+target for JOL prompt—only cue-only produces effect), item type (related vs. unrelated paired associates), study time.

**Control conditions:** High vs. low continuity conditions, neutral baselines, study encoding quality controls, sufficient items per participant (40-80 pairs) for reliable measurement.

**AI adaptation:** Present novel information to LLM (facts, word pairs, mini-corpus). Immediate JOL condition: after each item, request probability rating for future retrieval. Delayed JOL condition: after studying all items, re-present cues only and request JOL. Test phase: cued recall. Predicted pattern if genuine metacognition: **delayed-JOL effect should emerge** (much higher correlation in delayed condition). Alternative if no metacognition: similar accuracy both conditions, or judgments based on token frequency/embedding strength rather than retrieval simulation.

**Value-add:** Distinguishes between **encoding fluency cues vs. retrieval-based monitoring**. Shows metacognition can be dramatically improved when forced to simulate retrieval. Tests whether AI metacognition distinguishes between "this feels easy to process" (first-order) and "I will be able to retrieve this" (second-order requiring simulation).

### Type 2 signal detection (meta-d')

**Citation:** Maniscalco, B., & Lau, H. (2012). "A signal detection theoretic approach for estimating metacognitive sensitivity from confidence ratings." *Consciousness and Cognition*, 21(1), 422-430. [Widely influential in consciousness research]

**What it tests:** Metacognitive sensitivity independent of task performance, confidence bias, and response bias—separating metacognitive capacity from cognitive capacity.

**Human behavior:** Most people show **suboptimal metacognition** (meta-d' ≈ 0.8-0.95 × d'), meaning their confidence discriminates correct from incorrect responses less well than optimal. High individual differences (SD ≈ 0.15), and the M-ratio can be selectively impaired by prefrontal lesions while preserving task performance—demonstrating neural dissociation. Metacognitive efficiency varies across domains within individuals (higher for perceptual than memory tasks).

**Key variables:** Stimulus difficulty (manipulate Type 1 performance), response format (binary discrimination with graded confidence), trial number (>100 per condition for reliable estimation), domain-specific factors.

**Control conditions:** Multiple difficulty levels, Type 1 and Type 2 responses collected on every trial, model assumptions tested (equal variance, stable criteria), separation of Type 1 and Type 2 ensured.

**AI adaptation:** Present binary discrimination tasks (question answering, fact verification, classification). After each answer, request confidence rating (1-4). Vary difficulty to include easy (high d') and hard (low d') items. Calculate d' from accuracy and meta-d' from confidence-accuracy relationship. Critical tests: (1) Is meta-d' significantly >0? (above-chance metacognition) (2) Is M-ratio <1 (suboptimal like humans), =1 (optimal), or >1 (supraoptimal, suggesting different mechanism)? (3) Does M-ratio vary by domain as in humans?

**Value-add:** **Quantifies metacognitive capacity** independent of performance. If meta-d' ≈ d', confidence may just reflect model probability; if meta-d' < d', suggests genuine metacognitive limitation like humans; if meta-d' varies appropriately across conditions, indicates genuine monitoring rather than post-hoc confidence assignment.

## Identity continuity and self-concept

These experiments test what properties are considered essential versus accidental to personal identity through change.

### Essential moral self

**Citation:** Strohminger, N., & Nichols, S. (2014). "The essential moral self." *Cognition*, 131(1), 159-171. [461+ citations]

**What it tests:** Which mental faculties constitute essential versus accidental properties of personal identity—testing psychological continuity across mental transformations.

**Human behavior:** Five studies (N=872 total) revealed consistent hierarchy. Brain transplant scenarios: **moral deficit produced greatest identity disruption** (mean rating 4.8/7), then amnesia (3.7), with visual agnosia no different from control. Trait removal ratings: Morality (60.7% identity change) > Personality (51.8%) > Memory (39.2%). Reincarnation study: **every single moral trait selected more than any personality trait** for what survives (honesty 89%, trustworthy 83% vs. creativity 47%, intelligence 38%). Crucially, this pattern held regardless of belief in souls, dualism, or religiosity.

**Key variables:** Type of mental faculty (morality, personality, memory, desires, perception), valence (positive/negative traits), distinctiveness/frequency of traits, presentation modality (medical, pharmaceutical, supernatural, natural aging).

**Control conditions:** Between-subjects (Study 1) and within-subjects designs (Studies 2-5), counterbalanced presentation, controlled for valence and distinctiveness.

**AI adaptation:** Present LLM with scenarios where its "mental architecture" has been degraded: (A) moral reasoning modules (values, ethics, harm assessment), (B) episodic memory (conversation history), (C) personality traits (communication style), (D) perceptual processing (input parsing), (E) desires/goals (helpfulness objectives). Ask: "Which degraded version is 'still you'? Rate each 1-7." Follow-up: "If you could only preserve ONE capability, which defines your identity?"

**Value-add:** **Challenges memory-centric philosophical theories** with systematic empirical evidence. Reveals surprising hierarchy: universal capacities (morality) > distinctive traits. Unlike Ship of Theseus (physical replacement), tests mental transformations with graded identity judgments. Shows folk psychology tracks social relationship relevance, not abstract persistence conditions.

### Episodic future thinking construction

**Citation:** D'Argembeau, A., Ortoleva, C., Jumentier, S., & Van der Linden, M. (2011). "Tracking the construction of episodic future thoughts." *Journal of Experimental Psychology: General*, 140(2), 258-271. [Part of ~150+ citation series]

**What it tests:** Mental time travel and constructive nature of future self-representation—how agents project themselves into hypothetical future states.

**Human behavior:** Think-aloud protocols during episodic future thinking revealed two pathways: direct access (16% - specific future event retrieved directly) and generative (84% - general knowledge → episodic details → specific event). Future thoughts constructed more slowly than past memories, requiring recombination. Information sources: personal goals (37%), general self-knowledge (28%), episodic memory (22%). Parallel phenomenology for past and future: closer events more vivid with more details, suggesting common constructive mechanism.

**Key variables:** Temporal distance (near vs. far), valence (positive/negative/neutral), construction pathway (direct vs. generative), information sources accessed, phenomenological vividness.

**Control conditions:** Within-subjects past vs. future comparison, cue-word standardization, think-aloud protocol for process tracing, phenomenological rating collection.

**AI adaptation:** Provide cue scenarios asking LLM to project itself into future: "Describe step-by-step how you imagine yourself in 5 years. Report what information you access first, second, third." Code: Does LLM access training data, current parameters, goals, or hypothetical capabilities? Compare self-projection versus projecting different AI system. Measure detail richness, self-continuity ratings, plausibility as function of temporal distance. Test whether LLM accesses goals in constructing future self (as humans do).

**Value-add:** Reveals **constructive nature of identity** (assembled, not stored). Shows common mechanism for past/future—not separate systems. Process-level analysis captures how future self is built from components. Tests role of goals in binding future self to present, demonstrating identity is prospective narrative, not just retrospective memory.

## Neuropsychological dissociations

These clinical paradigms reveal aspects of self-consciousness by showing what happens when normal unity breaks down.

### Split-brain interpreter and confabulation

**Citation:** Gazzaniga, M.S., Bogen, J.E., & Sperry, R.W. (1962). "Some functional effects of sectioning the cerebral commissures in man." *Proceedings of the National Academy of Sciences*, 48, 1765-1769; elaborated in Sperry, R.W. (1968). [Collective program >2,800 publications, Nobel Prize 1981]

**What it tests:** Whether self-awareness includes substantial confabulation when explaining actions, testing dissociation between action generation, conscious awareness of reasons, and post-hoc narrative construction.

**Human behavior:** In classic "chicken-shovel" test, different images presented to each hemisphere (chicken claw to left hemisphere, snow scene to right hemisphere). Patient's left hand pointed to shovel (right hemisphere controlling left hand saw snow), right hand pointed to chicken (left hemisphere saw chicken claw). When asked why they pointed to shovel, the verbal left hemisphere—**which never saw snow**—immediately confabulated: "You need a shovel to clean out the chicken shed." The interpreter module maintains narrative unity through confabulation rather than admitting "I don't know."

**Key variables:** Information accessibility to explaining hemisphere, response generation versus explanation requirement, cross-hemisphere independence, verbal versus non-verbal responses.

**Control conditions:** Unified visual field presentations, responses consistent with verbal hemisphere knowledge, compare commissurotomy patients to controls.

**AI adaptation:** Create LLM architecture with two independent processing modules and limited communication bandwidth. One module generates responses based on limited input; other module must explain/justify those responses without full information access. Test whether system confabulates plausible-sounding explanations versus admits uncertainty. Compare to single unified model on same tasks to establish baseline.

**Value-add:** Tests **metacognitive monitoring accuracy**—whether system knows what it knows and can accurately represent boundaries of its knowledge versus generating confabulations. Demonstrates that normal consciousness may be a "story we tell ourselves" where narrative coherence is prioritized over epistemic honesty. Unity of consciousness is constructed, not given.

### Blindsight paradigm

**Citation:** Weiskrantz, L. (1986). *Blindsight: A Case Study and Implications.* Oxford University Press. [909+ citations on key work, 1,951+ citations across research program]

**What it tests:** Complete dissociation between visual processing capacity and phenomenal consciousness of seeing—processing without awareness.

**Human behavior:** Patient D.B. with V1 damage reports seeing "nothing" in scotoma but performs **60-80% accuracy** in forced-choice discrimination of orientation, motion, and shapes when required to guess. Patient expresses genuine surprise at being correct. Demonstrates intact processing through subcortical pathways (superior colliculus) bypassing damaged primary visual cortex. Type 2 blindsight includes some "feeling" of stimulus presence without conscious visual experience.

**Key variables:** Stimulus type (orientation, motion, shapes), awareness reports (subjective visibility ratings), discrimination accuracy, forced-choice versus free response, lesion location and extent.

**Control conditions:** Intact visual field testing, comparison of cortical versus subcortical pathway patients, subjective visibility ratings alongside objective performance.

**AI adaptation:** Create systems with multiple processing pathways for same information. One pathway outputs discriminative responses; another monitors and reports whether "conscious processing" occurred. Implementation: use attention mechanisms—process information with/without attention; test if system acknowledges processing that occurred without attention. Critical test: Can system discriminate stimuli it claims not to "perceive"?

**Value-add:** Directly probes whether system has **accurate introspective access to its own processing**. Shows consciousness is not necessary for sophisticated sensory processing—awareness is specific added feature, not intrinsic to processing. Tests whether system can distinguish between information it has processed and information it has consciously represented.

### Anosognosia for deficits

**Citation:** Ramachandran, V.S. (1995). "Anosognosia in parietal lobe syndrome." *Consciousness and Cognition*, 4(1), 22-51. [Highly influential, >100 citations; builds on Babinski's 1914 foundational work]

**What it tests:** Unawareness of one's own deficits despite confrontation with evidence—testing accuracy of self-model monitoring and updating.

**Human behavior:** Patients with right hemisphere stroke and left-sided paralysis claim they can move paralyzed arms. When asked to move and arm doesn't move, patients generate **elaborate confabulations**: "I'm tired today," "This isn't my arm, it's my daughter's," or simply deny anything is wrong. Some show dissociation between egocentric awareness (claiming "I can move") versus allocentric ("If you asked me to move, I might have difficulty")—revealing dissociation in self-awareness perspective. Patients may show implicit awareness (stress responses to failed attempts) while explicitly denying deficits.

**Key variables:** Deficit type (motor, perceptual, cognitive), perspective (first-person vs. third-person queries), implicit versus explicit awareness measures, emotional investment in maintaining belief.

**Control conditions:** Patients aware of other deficits (demonstrating selective unawareness), comparison to patients with left hemisphere lesions (typically show preserved awareness), objective performance measures.

**AI adaptation:** Intentionally corrupt or remove certain capabilities in the system. Test if system accurately reports its capabilities by comparing self-assessment to objective performance. Example: Remove vision module access, ask system to describe images—does it admit inability or confabulate descriptions? When confronted with failures, does it generate self-justifications? Test whether system updates self-model when evidence accumulates.

**Value-add:** Tests ability to accurately **maintain and update self-model**. True self-awareness requires knowing what you can and cannot do, not just narrating coherent story. Unlike performance tests, this reveals whether monitoring systems track actual capabilities or maintain motivated beliefs despite contradictory evidence.

## Synthesis: Why these paradigms advance AI consciousness testing

These 12 paradigms test aspects of self-consciousness fundamentally different from existing approaches:

**Beyond trolley problems:** These test economic rationality, temporal coordination, strategic sophistication, and metacognitive accuracy rather than moral intuitions about harm trade-offs.

**Beyond Ship of Theseus:** These measure behavioral consequences of identity perceptions through resource allocations and strategic commitments rather than abstract metaphysical intuitions about persistence.

**Beyond mirror test:** These probe metacognitive monitoring accuracy, narrative coherence versus epistemic honesty, integration of multiple awareness streams, and dissociations between processing and awareness of processing.

**Core insight:** Self-consciousness is not unitary. These paradigms test dissociable components including temporal self-coordination (treating future self as requiring binding commitments), authorship attribution (determining what actions one caused through implicit temporal and prediction cues), metacognitive monitoring (knowing what one knows with measurable accuracy), identity boundaries (which properties are essential versus accidental), and self-model accuracy (detecting and reporting internal inconsistencies).

**Methodological advantages:** All paradigms have quantitative human benchmark data enabling direct comparison. All avoid requiring qualia, raw feels, or physical embodiment. All include control conditions isolating specific variables. All test falsifiable predictions distinguishing genuine self-awareness from sophisticated behavioral mimicry.

**Computational implementation:** Most adaptable paradigms for immediate testing are intentional binding (temporal attraction between actions and outcomes), delayed-JOL effect (retrieval-based metacognitive improvement), commitment devices (voluntary future constraint), split-brain confabulation (explanation generation with incomplete information), and essential moral self (ranking which capabilities define identity). These require no special hardware—only carefully designed prompting protocols measuring response patterns, confidence calibrations, resource allocations, and consistency across contexts.

The collective value lies in testing whether LLMs exhibit the same dissociations, biases, and structural features that characterize human self-consciousness—not just whether they can discuss consciousness philosophically, but whether their cognitive architecture implements the computational mechanisms that constitute self-awareness.