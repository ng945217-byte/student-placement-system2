/**
 * scoring.ts
 * Shared frontend utility for 0-100 normalized feature performance scores.
 *
 * Thresholds:
 * - Green (Strong):            score >= 75
 * - Amber (Moderate):          50 <= score < 75
 * - Red (Needs Improvement):   score < 50
 */

import type { FeaturePerformanceScoreItem } from '../types'

export const SCORE_THRESHOLDS = {
  STRONG: 75,
  MODERATE: 50,
} as const

export function classifyScore(score: number | null | undefined): {
  status: 'Strong' | 'Moderate' | 'Needs Improvement' | 'Unavailable'
  color: 'green' | 'amber' | 'red' | 'gray'
} {
  if (score === null || score === undefined || isNaN(score)) {
    return { status: 'Unavailable', color: 'gray' }
  }
  if (score >= SCORE_THRESHOLDS.STRONG) {
    return { status: 'Strong', color: 'green' }
  }
  if (score >= SCORE_THRESHOLDS.MODERATE) {
    return { status: 'Moderate', color: 'amber' }
  }
  return { status: 'Needs Improvement', color: 'red' }
}

export function getScoreColorTokens(color: 'green' | 'amber' | 'red' | 'gray') {
  switch (color) {
    case 'green':
      return {
        bg: 'bg-emerald-50',
        text: 'text-emerald-700',
        border: 'border-emerald-200',
        bar: 'bg-emerald-500',
        barTrack: 'bg-emerald-100/60',
        badge: 'bg-emerald-100 text-emerald-800 border-emerald-200',
      }
    case 'amber':
      return {
        bg: 'bg-amber-50',
        text: 'text-amber-800',
        border: 'border-amber-200',
        bar: 'bg-amber-500',
        barTrack: 'bg-amber-100/60',
        badge: 'bg-amber-100 text-amber-800 border-amber-200',
      }
    case 'red':
      return {
        bg: 'bg-rose-50',
        text: 'text-rose-700',
        border: 'border-rose-200',
        bar: 'bg-rose-500',
        barTrack: 'bg-rose-100/60',
        badge: 'bg-rose-100 text-rose-800 border-rose-200',
      }
    case 'gray':
    default:
      return {
        bg: 'bg-slate-50',
        text: 'text-slate-600',
        border: 'border-slate-200',
        bar: 'bg-slate-300',
        barTrack: 'bg-slate-100',
        badge: 'bg-slate-100 text-slate-700 border-slate-200',
      }
  }
}

/**
 * Fallback client-side scoring generator in case legacy records lack pre-calculated backend scores.
 */
export function deriveClientFeatureScores(
  inputData: Record<string, any>
): FeaturePerformanceScoreItem[] {
  const scores: FeaturePerformanceScoreItem[] = []

  // 1. CGPA / Degree
  const cgpa = inputData.cgpa
  const degreeP = inputData.degree_p
  if (cgpa !== undefined && cgpa !== null) {
    const val = Number(cgpa)
    const norm = Math.max(0, Math.min(100, Math.round(val * 10 * 10) / 10))
    const { status, color } = classifyScore(norm)
    scores.push({
      feature: 'degree_p',
      label: 'CGPA & Degree Performance',
      raw_value: val,
      raw_display: `${val.toFixed(2)}/10 (${norm.toFixed(0)}%)`,
      score: norm,
      status,
      color,
      is_scorable: true,
      explanation: 'Undergraduate academic performance (benchmark: >=75 for distinction).',
    })
  } else if (degreeP !== undefined && degreeP !== null) {
    const val = Number(degreeP)
    const norm = Math.max(0, Math.min(100, Math.round(val * 10) / 10))
    const { status, color } = classifyScore(norm)
    scores.push({
      feature: 'degree_p',
      label: 'Undergraduate Degree Aggregate',
      raw_value: val,
      raw_display: `${val.toFixed(1)}%`,
      score: norm,
      status,
      color,
      is_scorable: true,
      explanation: 'Undergraduate academic aggregate percentage.',
    })
  } else {
    scores.push({
      feature: 'degree_p',
      label: 'CGPA & Degree Performance',
      raw_display: 'Not provided',
      score: null,
      status: 'Unavailable',
      color: 'gray',
      is_scorable: true,
      explanation: 'Degree academic record was omitted.',
    })
  }

  // 2. Communication Score
  const commVal = inputData.communication_score ?? inputData.mba_p
  if (commVal !== undefined && commVal !== null) {
    const val = Number(commVal)
    const norm = val <= 10 ? Math.max(0, Math.min(100, val * 10)) : Math.max(0, Math.min(100, val))
    const { status, color } = classifyScore(norm)
    scores.push({
      feature: 'mba_p',
      label: 'Communication & Professional Fluency',
      raw_value: val,
      raw_display: val <= 10 ? `${val.toFixed(1)}/10 (${norm.toFixed(0)}/100)` : `${val.toFixed(0)}/100`,
      score: norm,
      status,
      color,
      is_scorable: true,
      explanation: 'Verbal communication, presentation fluency, and interview articulation.',
    })
  } else {
    scores.push({
      feature: 'mba_p',
      label: 'Communication & Professional Fluency',
      raw_display: 'Not provided',
      score: null,
      status: 'Unavailable',
      color: 'gray',
      is_scorable: true,
      explanation: 'Communication assessment score was not provided.',
    })
  }

  // 3. Aptitude Test
  const etest = inputData.etest_p
  if (etest !== undefined && etest !== null) {
    const val = Number(etest)
    const norm = Math.max(0, Math.min(100, Math.round(val * 10) / 10))
    const { status, color } = classifyScore(norm)
    scores.push({
      feature: 'etest_p',
      label: 'Aptitude & Problem Solving',
      raw_value: val,
      raw_display: `${val.toFixed(0)}/100`,
      score: norm,
      status,
      color,
      is_scorable: true,
      explanation: 'Quantitative reasoning and logical problem-solving test score.',
    })
  } else {
    scores.push({
      feature: 'etest_p',
      label: 'Aptitude & Problem Solving',
      raw_display: 'Not provided',
      score: null,
      status: 'Unavailable',
      color: 'gray',
      is_scorable: true,
      explanation: 'Aptitude test score was not provided.',
    })
  }

  // 4. Work Experience & Internships
  const internships = inputData.internships_count
  const workex = inputData.workex
  if (internships !== undefined && internships !== null) {
    const count = Number(internships)
    const score = count >= 2 ? 100 : count === 1 ? 75 : 35
    const { status, color } = classifyScore(score)
    scores.push({
      feature: 'workex',
      label: 'Internship & Industry Experience',
      raw_value: count,
      raw_display: `${count} Completed`,
      score,
      status,
      color,
      is_scorable: true,
      explanation: 'Verified internship engagements and industry work experience.',
    })
  } else if (workex !== undefined && workex !== null) {
    const isYes = String(workex).toLowerCase().includes('yes')
    const score = isYes ? 85 : 35
    const { status, color } = classifyScore(score)
    scores.push({
      feature: 'workex',
      label: 'Industry Work Experience',
      raw_value: isYes ? 'Yes' : 'No',
      raw_display: isYes ? 'Yes (Completed)' : 'No (None reported)',
      score,
      status,
      color,
      is_scorable: true,
      explanation: 'Prior practical industry or internship experience.',
    })
  }

  // 5. Backlogs
  const backlogs = inputData.active_backlogs ?? inputData.backlogs
  if (backlogs !== undefined && backlogs !== null) {
    const count = Number(backlogs)
    const score = count === 0 ? 100 : count === 1 ? 50 : count === 2 ? 25 : 10
    const { status, color } = classifyScore(score)
    scores.push({
      feature: 'active_backlogs',
      label: 'Academic Standing (Backlogs)',
      raw_value: count,
      raw_display: count === 0 ? '0 (Clean Record)' : `${count} Active`,
      score,
      status,
      color,
      is_scorable: true,
      explanation:
        count === 0
          ? 'Zero active backlogs; eligible for all corporate recruitment drives.'
          : `${count} active backlog(s); presents eligibility hurdles with top recruiters.`,
    })
  }

  // 6. Senior Secondary (12th)
  if (inputData.hsc_p !== undefined && inputData.hsc_p !== null) {
    const val = Number(inputData.hsc_p)
    const { status, color } = classifyScore(val)
    scores.push({
      feature: 'hsc_p',
      label: 'Higher Secondary (12th) %',
      raw_value: val,
      raw_display: `${val.toFixed(1)}%`,
      score: val,
      status,
      color,
      is_scorable: true,
      explanation: 'Senior secondary educational benchmark.',
    })
  }

  // 7. Secondary School (10th)
  if (inputData.ssc_p !== undefined && inputData.ssc_p !== null) {
    const val = Number(inputData.ssc_p)
    const { status, color } = classifyScore(val)
    scores.push({
      feature: 'ssc_p',
      label: 'Secondary School (10th) %',
      raw_value: val,
      raw_display: `${val.toFixed(1)}%`,
      score: val,
      status,
      color,
      is_scorable: true,
      explanation: 'Foundational secondary school percentage.',
    })
  }

  // 8. Categorical attributes
  if (inputData.specialisation) {
    scores.push({
      feature: 'specialisation',
      label: 'Academic Specialisation',
      raw_value: String(inputData.specialisation),
      raw_display: inputData.specialisation.includes('Fin')
        ? 'Marketing & Finance (Mkt&Fin)'
        : 'Marketing & HR (Mkt&HR)',
      score: null,
      status: 'Categorical',
      color: 'gray',
      is_scorable: false,
      explanation: 'Academic track specialization (categorical attribute; non-scored).',
    })
  }

  if (inputData.degree_t) {
    scores.push({
      feature: 'degree_t',
      label: 'Degree Discipline',
      raw_value: String(inputData.degree_t),
      raw_display: String(inputData.degree_t),
      score: null,
      status: 'Categorical',
      color: 'gray',
      is_scorable: false,
      explanation: 'Undergraduate degree field (categorical attribute; non-scored).',
    })
  }

  return scores
}
