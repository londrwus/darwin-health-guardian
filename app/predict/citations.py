"""Research citations surfaced on every fired card (verified — docs/research/citations.md).

`short` → card citation label, `url` → source link, `finding` → plain-English
(reading age ~11) one-liner shown to the user.
"""
CITATIONS = {
    "R1": {
        "short": "Miller et al., PLOS ONE 2020",
        "url": "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0243693",
        "finding": "A wearable spotted a rising night-time breathing rate before people felt any COVID symptoms.",
    },
    "R2": {
        "short": "Paris Prospective & Framingham cohorts (Jouven, NEJM 2005)",
        "url": "https://www.nature.com/articles/s41598-024-70806-8",
        "finding": "A resting heart rate that keeps creeping up over months is linked to higher heart risk.",
    },
    "R3": {
        "short": "Studenski et al., JAMA 2011",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3080184/",
        "finding": "How fast someone walks is one of the best simple clues to their long-term health.",
    },
    "R4": {
        "short": "Plews et al., Sports Medicine 2013",
        "url": "https://pubmed.ncbi.nlm.nih.gov/23852425/",
        "finding": "When heart-rate variability drops for several days, the body is strained and under-recovered.",
    },
    "R5": {
        "short": "Windred et al., Sleep 2024",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10782501/",
        "finding": "Going to sleep and waking at steady times matters even more for health than hours slept.",
    },
    "R6": {
        "short": "Oura ovulation validation, JMIR 2025",
        "url": "https://www.jmir.org/2025/1/e60667",
        "finding": "Night-time body temperature follows a monthly pattern; a broken pattern can flag a change.",
    },
    "R7": {
        "short": "Apple iPhone Mobility Metrics (Apple, 2022)",
        "url": "https://www.apple.com/healthcare/docs/site/Measuring_Walking_Quality_Through_iPhone_Mobility_Metrics.pdf",
        "finding": "If both feet spend longer on the ground each step and steadiness drops, fall risk rises.",
    },
    "R8": {
        "short": "Eysenbach, JMIR 2005 (Law of Attrition)",
        "url": "https://www.jmir.org/2005/1/e11/",
        "finding": "People who stay engaged with a health plan get far better results than those who drift away.",
    },
    # ---- expanded top-Western-condition areas (docs/05b) ----
    "R10": {
        "short": "Lee et al., Diabetes Care 2020; Aune et al., 2015",
        "url": "https://pubmed.ncbi.nlm.nih.gov/32300048/",
        "finding": "When beat-to-beat heart variation falls and resting heart rate keeps rising, "
                   "diabetes becomes more likely in the years ahead — about a fifth more risk per 10 extra beats a minute.",
    },
    "R11": {
        "short": "Shen et al., Medicine 2020; Schroeder et al., Hypertension 2003",
        "url": "https://pubmed.ncbi.nlm.nih.gov/32150086/",
        "finding": "A faster resting heart rate makes high blood pressure more likely — about 9% more for every extra 10 beats a minute — and a less-varied heartbeat adds to it.",
    },
    "R12": {
        "short": "Perez et al., NEJM 2019 (Apple Heart Study)",
        "url": "https://www.nejm.org/doi/full/10.1056/NEJMoa1901183",
        "finding": "When a smartwatch warns that your pulse looks irregular, a proper heart trace confirms an irregular rhythm about 84 times out of 100.",
    },
    "R13": {
        "short": "Hayano et al., PLoS ONE 2020; Navarro-Martínez et al., 2021",
        "url": "https://pubmed.ncbi.nlm.nih.gov/33166293/",
        "finding": "A wrist device that reads your pulse and oxygen can spot the tell-tale dip-and-surge pattern of sleep apnea — over 11 an hour flagged the more serious cases about 85% of the time.",
    },
    "R14": {
        "short": "Tilquin et al., PLOS Digital Health 2026; Hawthorne et al., 2022",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC13218495/",
        "finding": "A wearable watching heart rate, breathing rate and oxygen can spot a COPD flare-up coming about 4–5 days early — heart rate up, breathing faster, oxygen dropping is the warning sign.",
    },
    "R15": {
        "short": "Mandsager et al., JAMA Netw Open 2018; Paluch et al., Lancet Public Health 2022",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC6324439/",
        "finding": "Among 122,000 people the least fit were about five times more likely to die over the years than the fittest — and getting fitter kept helping, with no ceiling.",
    },
    "R16": {
        "short": "Peppard et al., JAMA 2000; NHLBI 5% convention",
        "url": "https://pubmed.ncbi.nlm.nih.gov/11122588/",
        "finding": "Putting on about 10% more body weight makes breathing pauses during sleep roughly a third worse, so weight gain and sleep problems often travel together.",
    },
    "R17": {
        "short": "Tazawa et al., J Affect Disord 2019; Koch et al., Psychol Med 2019",
        "url": "https://pubmed.ncbi.nlm.nih.gov/31060012/",
        "finding": "Activity trackers show people with low mood move much less in the daytime and wake more at night, and their heartbeat varies less.",
    },
}
