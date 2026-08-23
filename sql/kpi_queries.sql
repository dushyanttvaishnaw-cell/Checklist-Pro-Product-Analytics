-- ============================================================
-- Checklist Pro Product Analytics — KPI Queries
-- Database: data/checklistpro.db
-- Tables: users, funnel_events, checklists, weekly_sessions
-- ============================================================

-- 1. Activation funnel: count and conversion rate at each step
SELECT
    event,
    COUNT(DISTINCT user_id) AS users_reached,
    ROUND(100.0 * COUNT(DISTINCT user_id) /
          (SELECT COUNT(*) FROM users), 1) AS pct_of_all_signups
FROM funnel_events
GROUP BY event
ORDER BY
    CASE event
        WHEN 'signed_up' THEN 1
        WHEN 'browsed_template_library' THEN 2
        WHEN 'created_first_checklist' THEN 3
        WHEN 'customized_checklist' THEN 4
        WHEN 'completed_first_task' THEN 5
        WHEN 'returned_within_7_days' THEN 6
    END;

-- 2. Template popularity vs. completion-driving power
-- Business question: which templates get chosen most, and which ones
-- actually drive users to activate (customize + complete a task)?
SELECT
    template,
    COUNT(*) AS times_created,
    ROUND(100.0 * SUM(CASE WHEN exported THEN 1 ELSE 0 END) / COUNT(*), 1) AS export_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN ai_generated THEN 1 ELSE 0 END) / COUNT(*), 1) AS ai_generated_pct
FROM checklists
GROUP BY template
ORDER BY times_created DESC;

-- 3. AI generator adoption vs. manual creation — does it change export behavior?
-- Business question: is the AI generator actually a value driver or just a novelty?
SELECT
    ai_generated,
    COUNT(*) AS checklists_created,
    ROUND(100.0 * SUM(CASE WHEN exported THEN 1 ELSE 0 END) / COUNT(*), 1) AS export_rate_pct
FROM checklists
GROUP BY ai_generated;

-- 4. Week-over-week retention curve (from first activation)
SELECT
    week_index,
    COUNT(DISTINCT user_id) AS active_users,
    ROUND(100.0 * COUNT(DISTINCT user_id) /
          (SELECT COUNT(DISTINCT user_id) FROM weekly_sessions WHERE week_index = 0), 1) AS pct_retained
FROM weekly_sessions
GROUP BY week_index
ORDER BY week_index;

-- 5. Acquisition source vs. activation rate
-- Business question: which acquisition channel brings users who actually activate?
SELECT
    u.acquisition_source,
    COUNT(DISTINCT u.user_id) AS signups,
    COUNT(DISTINCT f.user_id) AS activated,
    ROUND(100.0 * COUNT(DISTINCT f.user_id) / COUNT(DISTINCT u.user_id), 1) AS activation_rate_pct
FROM users u
LEFT JOIN funnel_events f
    ON u.user_id = f.user_id AND f.event = 'created_first_checklist'
GROUP BY u.acquisition_source
ORDER BY activation_rate_pct DESC;
