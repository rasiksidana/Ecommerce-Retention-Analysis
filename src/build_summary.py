"""Build reports/summary.pdf, a two-page summary for a business reader."""
import json

import pandas as pd
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer

from build_db import ROOT

RESULTS = ROOT / "reports" / "results"
WIDTH = A4[0] - 40 * mm

BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=14.5, spaceAfter=6,
                      textColor=HexColor("#191919"))
TITLE = ParagraphStyle("title", parent=BODY, fontName="Helvetica-Bold", fontSize=18, leading=22, spaceAfter=8)
HEAD = ParagraphStyle("head", parent=BODY, fontName="Helvetica-Bold", fontSize=12, leading=16, spaceBefore=8,
                      spaceAfter=4)
NOTE = ParagraphStyle("note", parent=BODY, fontSize=8.5, leading=12, textColor=HexColor("#666666"))


def figure(name, width=WIDTH * 0.86):
    img = Image(str(ROOT / "reports" / "figures" / f"{name}.png"))
    img.drawHeight, img.drawWidth = img.imageHeight * width / img.imageWidth, width
    return img


def table(name):
    return pd.read_csv(RESULTS / f"{name}.csv")


def main() -> None:
    stats = json.loads((RESULTS / "stats.json").read_text())
    on_time, late = table("10_headline").to_dict("records")
    r = stats["retention_180d"]
    cox = stats["cox"]
    survey = table("13_survey_timing").set_index(["timing", "surveyed_before_arrival"])
    asked_early = survey.xs(True, level=1)["reviewed_orders"].sum() / survey["reviewed_orders"].sum()
    small = survey.loc["1. 1-3 days late"]["avg_review"]
    states = table("16_states").set_index("customer_state")
    kept, missed = table("17_late_cause").to_dict("records")
    avoidable = missed["late_orders"] - missed["orders"] * kept["late_rate"]
    extra = r["extra_customers_if_gap_closed"]
    value = stats["avg_repeat_order_value"]

    p = Paragraph
    story = [
        p("Late deliveries wreck reviews, but fixing them is unlikely to bring many customers back", TITLE),
        p(f"I studied {on_time['orders'] + late['orders']:,} delivered orders from Olist, a Brazilian online "
          "marketplace, placed between September 2016 and August 2018. The question was whether late deliveries "
          "explain why customers don't return.", BODY),
        p(f"<b>Mostly, they don't.</b> Only {r['on_time']['rate']:.1%} of customers ordered again within 180 days of "
          f"an on-time first delivery, and {r['late']['rate']:.1%} after a late one. Late delivery does damage "
          f"reviews: the average falls from {on_time['avg_review']:.1f} to {late['avg_review']:.1f} out of 5.", BODY),
        p("Reviews", HEAD),
        p(f"{late['share_of_orders']:.1%} of orders arrived after the promised date. Those orders were worth "
          f"R${late['order_value'] / 1e6:.2f} million. {late['bad_review_rate']:.0%} of the reviewed ones got 1 or 2 "
          f"stars, against {on_time['bad_review_rate']:.0%} of on-time orders.", BODY),
        figure("reviews_by_lateness"),
        p("Customers react to the missed promise as well as the wait. Among orders that took equally long, those that "
          "missed the promised date scored more than a star lower.", BODY),
        figure("same_wait"),
        PageBreak(),
        p("Repeat orders", HEAD),
        figure("repeat_rate", WIDTH * 0.8),
        p(f"Customers with a late first order may return a little less often. A model that compares customers from the "
          f"same month and state puts their return rate {1 - cox['hazard_ratio']:.0%} lower (95% interval "
          f"{1 - cox['ci'][1]:.0%} to {1 - cox['ci'][0]:.0%}), but a second model limited to 180 days could not "
          f"confirm a gap. Even if the gap is real, closing it would have won back about {extra:.0f} of the "
          f"{r['late']['customers']:,} late customers studied, worth roughly R${round(extra * value, -3):,.0f}.", BODY),
        p("What to do", HEAD),
        p(f"<b>1. Ask for the review after the parcel arrives.</b> {asked_early:.0%} of the late orders with a review were surveyed "
          f"before delivery. Among orders 1 to 3 days late, those surveyed early scored {small[True]:.1f} and those "
          f"surveyed after arrival scored {small[False]:.1f}. Test this on a random half of orders first, because "
          "the two groups may differ in other ways.", BODY),
        p(f"<b>2. Set more realistic dates where they are missed most.</b> Rio de Janeiro has "
          f"{states.loc['RJ', 'late_rate']:.0%} late orders and São Paulo {states.loc['SP', 'late_rate']:.0%}. The "
          "worst months were November 2017 and February to March 2018. A longer promise could put some buyers off, "
          "so watch sales while testing it.", BODY),
        p(f"<b>3. Chase sellers who hand parcels over late.</b> Their orders arrive late {missed['late_rate']:.0%} of "
          f"the time, against {kept['late_rate']:.0%} for the rest. Bringing them level would avoid up to "
          f"{avoidable:,.0f} late orders, {avoidable / late['orders']:.0%} of the total. Most late orders were "
          "handed over on time, so delivery itself needs attention too.", BODY),
        p("<b>4. Treat repeat orders as a separate problem.</b> With so few customers returning after a good "
          "delivery, reminders, offers or a wider range are better things to test than faster shipping.", BODY),
        p("Limits", HEAD),
        p("This is past data, not an experiment, so it shows links and can't prove causes. It has no cost, visit or "
          "marketing data. Customers who left the site for good can't be told apart from those who simply had "
          "nothing to buy. The 180-day comparison only includes customers with 180 days of follow-up, and only counts "
          "orders placed after the first parcel arrived.", NOTE),
        p("Data: Brazilian E-Commerce Public Dataset by Olist (Kaggle).", NOTE),
    ]
    SimpleDocTemplate(str(ROOT / "reports" / "summary.pdf"), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                      topMargin=16 * mm, bottomMargin=14 * mm, title="Late deliveries and customer retention",
                      author="Rasik Sidana").build(story)
    print("Wrote reports/summary.pdf")


if __name__ == "__main__":
    main()
