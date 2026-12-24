"""Stylesheet rules for the learning screens: Study, Study Plan, Settings.

Built from the same palette and metrics as every other screen: a word waiting
is a square, a day is a column over its name, an answer turns green or red,
and orange is only what comes next.
"""

from __future__ import annotations

from .palette import DISPLAY_FONT_STACK, METRICS, Palette


def learning_rules(p: Palette) -> str:
    m = METRICS
    return f"""
/* ------------------------------------------------------------- study page */

#TodayTitle {{
    font-family: {DISPLAY_FONT_STACK};
    font-size: 18px;
    font-weight: 800;
    color: {p.text};
    background: transparent;
}}

#Chip {{
    background-color: {p.surface};
    color: {p.text};
    border: 1px solid {p.border};
    border-radius: 0;
    padding: 4px 10px;
    font-size: 13px;
}}
#Chip:hover {{ border-color: {p.border_strong}; }}
#Chip[tone="hard"] {{
    background-color: {p.surface_sunken};
    color: {p.text};
    border-color: {p.surface_sunken};
}}
#Chip[tone="done"] {{ color: {p.text_muted}; background-color: {p.surface_sunken}; }}
/* The four answers: a miss is red, the rest are steps of ink. */
#Chip[tone="again"] {{
    background-color: {p.wrong_soft}; color: {p.wrong_text}; border-color: {p.wrong_soft};
}}
#Chip[tone="hard-answer"] {{ color: {p.text}; }}
#Chip[tone="good"] {{
    background-color: {p.known_soft}; color: {p.known_text}; border-color: {p.known_soft};
}}
#Chip[tone="easy"] {{
    background-color: {p.known}; color: {p.text_on_accent}; border-color: {p.known};
}}
#Chip[clickable="true"]:hover {{ border-color: {p.accent}; }}
#LevelLabel {{
    color: {p.text_muted};
    font-size: 13px;
    font-weight: 700;
    background: transparent;
}}

/* A day of the week ahead: a square-cut column, its count and its name. */
#DayTile {{ background: transparent; border: none; }}
#DayName {{ font-size: 13px; color: {p.text_muted}; background: transparent; }}
#DayTile[today="true"] #DayName {{ color: {p.text}; font-weight: 700; }}
#DayCount {{ font-size: 16px; font-weight: 700; color: {p.text}; background: transparent; }}
#DayCount[empty="true"] {{ color: {p.text_faint}; }}

/* ---------------------------------------------------------- review session */

/* The question is on the page; only what can be pressed has an edge. */
#SessionCard {{ background: transparent; border: none; }}
#CardFooter {{ font-size: 12px; color: {p.text_faint}; background: transparent; }}
/* An action that lives in the card's footer: footer-sized, so it does not
   compete with the four answers, and clearly a link when pointed at. */
QPushButton#FooterAction {{
    font-size: 12px;
    color: {p.text_muted};
    background: transparent;
    border: none;
    padding: 2px 6px;
}}
QPushButton#FooterAction:hover {{ color: {p.text}; }}
QPushButton#FooterAction:focus {{ color: {p.text}; text-decoration: underline; }}
/* A text link in a column of text: no padding, so it starts where the
   text above it starts. */
QPushButton#LinkButton {{
    font-size: 13px;
    font-weight: 700;
    color: {p.text};
    background: transparent;
    border: none;
    padding: 2px 0;
    text-align: left;
}}
QPushButton#LinkButton:hover {{ text-decoration: underline; }}
QPushButton#LinkButton:focus {{ text-decoration: underline; }}

QPushButton#AnswerButton {{
    border-radius: {m.radius_md}px;
    padding: 0;
    min-height: 58px;
}}
QPushButton#AnswerButton[variant="known-solid"] {{
    background-color: {p.known};
    border: 1px solid {p.known};
}}
QPushButton#AnswerButton[variant="known-solid"]:hover {{
    background-color: {p.known_hover};
    border-color: {p.known_hover};
}}
#AnswerTitle {{ font-size: 15px; font-weight: 600; background: transparent; color: {p.text}; }}
#AnswerSub {{ font-size: 11px; background: transparent; color: {p.text_muted}; }}
QPushButton[variant="again"] {{ border: 1px solid {p.wrong}; }}
QPushButton[variant="good"] {{
    background-color: {p.surface_sunken};
    border: 1px solid {p.accent};
}}
QPushButton[variant="known-solid"] #AnswerTitle,
QPushButton[variant="known-solid"] #AnswerSub {{
    color: {p.text_on_accent};
}}
/* Qt ignores pseudo-states on an ancestor in a descendant selector, so a
   ":hover #AnswerTitle" rule would apply all the time. Instead the answer
   buttons keep their soft fill on hover and only the border strengthens,
   which keeps the label colours right in both states. */
QPushButton#AnswerButton:hover {{ border: 1px solid {p.accent}; }}
QPushButton#AnswerButton[variant="again"]:hover {{ border: 2px solid {p.wrong}; }}
QPushButton#AnswerButton[variant="good"]:hover {{ border: 2px solid {p.accent}; }}
#AnswerKey {{
    background-color: {p.surface_sunken};
    border: none;
    font-size: 13px;
    font-weight: 700;
    color: {p.text};
}}
QPushButton[variant="good"] #AnswerKey {{ background-color: {p.surface}; }}
QPushButton[variant="known-solid"] #AnswerKey {{
    background-color: {p.text_on_accent};
    color: {p.accent};
}}

/* ---------------------------------------------------------------- settings */

#SettingsGroup {{
    background-color: {p.surface};
    border: 1px solid {p.border};
    border-radius: {m.radius_md}px;
}}
#SettingRow {{ background: transparent; }}
#RowDivider {{ background-color: {p.border}; border: none; }}
#SettingTitle {{ font-size: 14px; color: {p.text}; background: transparent; }}
#SettingHint {{ font-size: 12px; color: {p.text_muted}; background: transparent; }}
#GroupTitle {{
    font-size: 15px;
    font-weight: 700;
    color: {p.text};
    background: transparent;
}}

/* ------------------------------------------------------------ first-run setup */

#SetupIntro {{ font-size: 14px; color: {p.text_muted}; background: transparent; }}
#SetupNumber {{
    font-size: 13px; font-weight: 800;
    color: {p.text_on_accent}; background-color: {p.accent};
}}
#SetupWarning {{ font-size: 13px; color: {p.signal_text}; background: transparent; }}

/* ------------------------------------------------------------ word history */

#HistoryFact {{ background: transparent; border: none; border-top: 2px solid {p.accent}; }}
#HistoryFactCaption {{
    font-size: 13px;
    color: {p.text_muted}; background: transparent;
}}
#HistoryFactValue {{ font-size: 14px; font-weight: 700; color: {p.text}; background: transparent; }}
#HistoryWhy {{
    font-size: 13px; color: {p.text};
    background-color: {p.accent_soft};
    border-radius: {m.radius_md}px;
    padding: 10px 12px;
}}
#HistorySteps {{
    background-color: {p.surface};
    border: 1px solid {p.border};
    border-radius: {m.radius_md}px;
}}
#HistoryStep {{ background: transparent; border-top: 1px solid {p.border}; }}
#HistoryStep[first="true"] {{ border-top: none; }}
#HistoryDay {{ font-size: 12px; color: {p.text_faint}; background: transparent; }}
#HistoryDetail {{ font-size: 13px; color: {p.text}; background: transparent; }}
#HistoryDetail[undone="true"] {{ color: {p.text_faint}; text-decoration: line-through; }}
#HistoryUndone {{ font-size: 12px; color: {p.text_muted}; background: transparent; }}
#HistorySkill {{ font-size: 13px; color: {p.text_muted}; background: transparent; }}

/* ---------------------------------------------------------------- progress */

#SubsectionTitle {{
    font-size: 14px; font-weight: 700;
    color: {p.text}; background: transparent;
}}
#EvidenceLine {{ font-size: 13px; color: {p.text}; background: transparent; }}
#SuggestionRow {{ background: transparent; border-top: 1px solid {p.border}; }}
#SuggestionRow[first="true"] {{ border-top: none; }}

/* -------------------------------------------------------------- study plan */

#PlanListRow {{
    background-color: {p.surface};
    border: 1px solid {p.border};
    border-radius: {m.radius_md}px;
}}
#PlanListRow[selected="true"] {{ border-color: {p.accent}; background-color: {p.accent_soft}; }}
#PlanListName {{ font-size: 14px; font-weight: 600; color: {p.text}; background: transparent; }}
#PlanListMeta {{ font-size: 12px; color: {p.text_faint}; background: transparent; }}
/* Rows stand aside while All my lists is ticked. The labels carry the state
   themselves: Qt ignores :disabled on an ancestor in a descendant selector. */
#PlanListName:disabled {{ color: {p.text_faint}; }}
#PlanListMeta:disabled {{ color: {p.text_faint}; }}
#PlanListRow:disabled {{ background-color: {p.surface_sunken}; }}
#SummaryBox {{
    background-color: {p.accent_soft};
    border-radius: {m.radius_md}px;
}}
#SummaryText {{ font-size: 13px; color: {p.text}; background: transparent; }}
/* ------------------------------------------------------- review card */

#TaskLabel {{
    font-size: 13px;
    color: {p.text_muted};
    background: transparent;
}}
/* The question: a definition. Large enough to be the thing on screen,
   smaller than a word on its own. */
#PromptLabel {{
    font-size: 26px;
    font-weight: 700;
    color: {p.text};
    background: transparent;
}}
/* A context: a sentence, read rather than scanned, the word in bold. */
#ContextPrompt {{
    font-size: 24px;
    color: {p.text};
    background: transparent;
}}
#PromptDetail {{ font-size: 14px; color: {p.text_muted}; background: transparent; }}
/* A definition as an option: left-aligned beside its key, wrapped. */
#OptionText {{ font-size: 14px; color: {p.text}; background: transparent; }}
QPushButton#AnswerButton[result="right"] #OptionText {{ color: {p.right_text}; }}
QPushButton#AnswerButton[result="wrong"] #OptionText {{ color: {p.wrong_text}; }}
QPushButton#AnswerButton[result="right"] {{
    background-color: {p.right_soft};
    border: 1px solid {p.right};
}}
QPushButton#AnswerButton[result="wrong"] {{
    background-color: {p.wrong_soft};
    border: 1px solid {p.wrong};
}}
QPushButton#AnswerButton[result="right"] #AnswerTitle {{ color: {p.right_text}; }}
QPushButton#AnswerButton[result="right"] #AnswerKey {{
    background-color: {p.right}; color: {p.surface};
}}
QPushButton#AnswerButton[result="wrong"] #AnswerKey {{
    background-color: {p.wrong}; color: {p.surface};
}}
QPushButton#AnswerButton[result="wrong"] #AnswerTitle {{ color: {p.wrong_text}; }}
/* After an answer: the right word and its definition, on the answer's colour. */
#ResultPanel {{
    background-color: {p.surface_sunken};
    border-radius: {m.radius_md}px;
}}
#ResultPanel[tone="good"] {{ background-color: {p.right_soft}; }}
#ResultPanel[tone="bad"] {{ background-color: {p.wrong_soft}; }}
#ResultTitle {{ font-size: 18px; font-weight: 800; color: {p.text}; background: transparent; }}
#ResultPanel[tone="good"] #ResultTitle {{ color: {p.right_text}; }}
#ResultPanel[tone="bad"] #ResultTitle {{ color: {p.wrong_text}; }}
#ResultLine {{ font-size: 14px; color: {p.text}; background: transparent; }}
#ResultNote {{ font-size: 13px; color: {p.text_muted}; background: transparent; }}
#TeachText {{
    font-size: 17px;
    color: {p.text};
    background: transparent;
}}

/* ------------------------------------------------------- the day, one card */

/* The count is the screen: as large as a word under study. */
#TodayFigure {{
    font-family: {DISPLAY_FONT_STACK};
    font-size: 48px;
    font-weight: 800;
    letter-spacing: -2px;
    color: {p.text};
    background: transparent;
}}
#TodayFigure[lead="true"] {{ font-size: 96px; letter-spacing: -4px; }}
#TodayFigure[idle="true"] {{ color: {p.text_faint}; }}
#TodayHeadline {{
    font-size: 17px;
    font-weight: 700;
    color: {p.text};
    background: transparent;
}}
#TodayDetail {{ font-size: 14px; color: {p.text_muted}; background: transparent; }}
"""
