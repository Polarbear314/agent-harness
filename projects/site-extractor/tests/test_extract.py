"""Tests for src/extract.py. Articles and model replies are made up.

Run from projects/site-extractor/: python3 -m unittest tests.test_extract
"""
import contextlib
import csv
import io
import json
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from src.extract import (IN_TURN, MAIN, REPO, extract, facility_names, instructions, pick_capacity,
                         quote_in, run, stated_mw)

ARTICLE = """https://example.com/a1
Acme has begun building the 100 MW first phase of its Wiscasset data center.
The site is in Lincoln County, and officials call it \u201ca big step.\u201d
"""


def fact(value="", quote="", **extra):
    return {"value": value, "quote": quote, **extra}


STEP = {"operating": "operating: running now", "under_construction": "under_construction: being built now",
        "proposed": "proposed: planned, or waiting for a decision",
        "cancelled": "cancelled: withdrawn, rejected or over", "": "not stated"}
COMPANY, PASSING = "another project of the same company", "background, comparison or passing mention"


def stage(value="", quote="", on_hold=False, before=""):
    return {"step": STEP.get(value, value), "quote": quote, "on_hold": on_hold,
            "step_before_hold": STEP[before]}


def mw(value, quote="100 MW", covers="full total"):
    return {"mw": value, "quote": quote, "covers": covers}


def county(value="", quote="in Lincoln County", site_is_in_it=True):
    return fact(value, quote, site_is_in_it=site_is_in_it)


def site(town="Wiscasset", project_name="", developer="Acme", status=None, figures=(),
         county_=None, kind="data center", place="", role="builds, plans or runs it",
         building=False, why=MAIN, running=""):
    return {"role": why, "part_already_running": {"quote": running, "answer": bool(running)},
            "kind": kind, "project_name": project_name, "developer": developer,
            "developer_role": role, "town": town, "place": place, "status": status or stage(),
            "another_part_being_built": building, "mw_figures": list(figures),
            "county": county_ or county()}


BUILDING = stage("under_construction", "has begun building")


def reply_with(sites, listed=("x",), covers="several sites in turn", shared=("", "")):
    return json.dumps({"article_is_about": "", "covers": covers, "data_centers": list(listed),
                       "shared_county": {"value": shared[0], "quote": shared[1]},
                       "sites": list(sites)})


def fake(*sites):
    listed = [f"{s['developer']} {s['town']}" for s in sites]
    return lambda system, text: reply_with(sites, listed)


class Extract(unittest.TestCase):
    def rows(self, *sites):
        return extract("a1", ARTICLE, fake(*sites))[0]

    def test_keeps_values_with_a_real_quote(self):
        rows, _, blanked = extract("a1", ARTICLE, fake(site(
            figures=[mw("100", "the 100 MW first phase", "phase being built")], status=BUILDING,
            county_=county("Lincoln"))))
        self.assertEqual(rows, [{
            "article": "a1", "url": "https://example.com/a1", "site": "Acme Wiscasset",
            "capacity_mw": "100", "status": "under_construction", "county": "Lincoln"}])
        self.assertEqual(blanked, [])

    def test_blanks_a_value_whose_quote_is_not_in_the_article(self):
        rows, _, blanked = extract("a1", ARTICLE, fake(site(
            status=BUILDING, county_=county("York", "in York County"))))
        self.assertEqual(rows[0]["county"], "")
        self.assertEqual(len(blanked), 1)

    def test_blanks_a_value_with_no_quote(self):
        self.assertEqual(self.rows(site(status=BUILDING, county_=county("Lincoln", "")))[0]["county"], "")

    def test_quote_may_differ_in_spacing_capitals_and_quote_marks(self):
        quote = "Wiscasset data center. the site is in Lincoln County, and officials call it \"a big"
        self.assertEqual(self.rows(site(county_=county("Lincoln", quote)))[0]["county"], "Lincoln")

    def test_blanks_a_status_not_on_the_list(self):
        for value in ("rumored", "unknown", "Operating"):
            rows = self.rows(site(figures=[mw("100")],
                                  status=stage(value, "has begun building")))
            self.assertEqual(rows[0]["status"], "", value)

    def test_blanks_a_county_the_site_is_not_in(self):
        rows = self.rows(site(status=BUILDING, county_=county("Lincoln", site_is_in_it=False)))
        self.assertEqual(rows[0]["county"], "")

    def test_drops_a_site_that_is_not_a_data_center(self):
        for kind in ("power plant", "other"):
            self.assertEqual(self.rows(site(status=BUILDING, kind=kind))[0]["site"], "", kind)

    def test_drops_a_crypto_mine_called_a_data_center(self):
        for text, wanted in (("Tovar runs a Bitcoin mining facility in Orrin.", ""),
                             ("Tovar runs a crypto-mining data center in Orrin.", ""),
                             ("Tovar runs a cryptocurrency mine in Orrin.", ""),
                             ("Tovar runs a data center in Orrin for a bitcoin exchange.", "Tovar Orrin"),
                             ("Tovar, a cryptocurrency mining company, runs a data center in Orrin.", "Tovar Orrin"),
                             ("Tovar runs a hall in Orrin that is moving from Bitcoin mining to AI.", "Tovar Orrin")):
            reply = reply_with([site("Orrin", "", "Tovar", stage("operating", text))])
            rows = extract("a1", "https://example.com/a1\n" + text, lambda *_: reply)[0]
            self.assertEqual(rows[0]["site"], wanted, text)

    def test_site_name_rule(self):
        for wanted, given in (
                ("Lincoln County", {"project_name": "Lincoln County"}),
                ("Acme Wiscasset", {}),
                ("Unnamed Wiscasset", {"developer": ""}),
                ("Acme Wiscasset", {"project_name": "Not In Article"}),
                ("Acme Wiscasset", {"project_name": "Wiscasset data center"}),
                ("", {"town": "Bath"})):
            self.assertEqual(self.rows(site(status=BUILDING, **given))[0]["site"], wanted)

    def test_drops_a_site_with_no_facts_left(self):
        rows = self.rows(site(status=BUILDING), site("Lincoln"))
        self.assertEqual([r["site"] for r in rows], ["Acme Wiscasset"])

    def test_article_with_no_sites_gets_one_row(self):
        self.assertEqual(self.rows(), [{
            "article": "a1", "url": "https://example.com/a1", "site": "",
            "capacity_mw": "", "status": "", "county": ""}])

    def test_model_gets_the_rules_and_not_the_url(self):
        seen = []
        extract("a1", ARTICLE, lambda system, text: seen.append((system, text)) or 
                reply_with([], []))
        self.assertIn("# Extraction rules", seen[0][0])
        self.assertNotIn("timestamp:", instructions())
        self.assertNotIn("example.com", seen[0][1])


class Quotes(unittest.TestCase):
    TEXT = "Tovar filed plans with the Larch County clerk on Monday, and the plans show six halls."

    def test_accepts_dots_at_either_end(self):
        for quote in ("Tovar filed plans with the Larch County clerk...",
                      "...with the Larch County clerk on Monday",
                      "\u2026 the plans show six halls \u2026",
                      "\"...the plans show six halls\""):
            self.assertTrue(quote_in(quote, self.TEXT), quote)

    def test_rejects_dots_with_missing_text_or_under_three_words(self):
        for quote in ("...", "\u2026", "", "Larch County...", "...six halls...",
                      "Tovar filed plans with the Birch County clerk...",
                      "Tovar filed plans ... six halls", "Tovar filed plans ... show nine halls",
                      "the plans show six ... Tovar filed plans"):
            self.assertFalse(quote_in(quote, self.TEXT), quote)

    def test_accepts_dots_in_the_middle_if_the_pieces_are_close(self):
        self.assertTrue(quote_in("Tovar filed plans ... show six halls", self.TEXT))
        far = "Tovar filed plans. " + "It rained all day. " * 40 + "The county said no."
        self.assertFalse(quote_in("Tovar filed plans ... the county said no", far))

    def test_short_quote_without_dots_still_works(self):
        self.assertTrue(quote_in("Larch County", self.TEXT))


class FacilityNames(unittest.TestCase):
    def name(self, text, *sites, listed=None):
        listed = listed or [f"{s['developer']} {s['town']}" for s in sites]
        reply = reply_with(sites, listed)
        rows, _, _ = extract("a1", "https://example.com/a1\n" + text, lambda *_: reply)
        return [r["site"] for r in rows]

    def tovar(self, town="Bellhaven", project_name=""):
        return site(town, project_name, "Tovar", status=stage("operating", "is running"))

    def test_finds_names_in_text(self):
        for text, wanted in (
                ("Staff at the Fenwick Data Center cheered.", ["Fenwick Data Center"]),
                ("Tovar's Orrin Vale Campus is full.", ["Orrin Vale Campus"]),
                ("The Tovar Fenwick Campus grew. Fenwick Campus is full.", ["Fenwick Campus"]),
                ("It left Orrin. St. Fenwick Campus is full.", ["St. Fenwick Campus"]),
                ("The Data Center is full. Tovar's Campus is too.", []),
                ("Tovar runs a data center and a campus in Bellhaven.", []),
                ("It is next to the Bellhaven College Campus.", []),
                ("Tovar Opens Huge Fenwick Data Center\n\nIt is running.", [])):
            self.assertEqual(facility_names(text), wanted, text)

    def test_used_before_developer_plus_town(self):
        text = "The Tovar Data Center in Bellhaven is running."
        self.assertEqual(self.name(text, self.tovar()), ["Tovar Data Center"])
        self.assertEqual(self.name(text, self.tovar(project_name="Tovar site")), ["Tovar Data Center"])

    def test_name_the_model_listed_for_the_only_site(self):
        text = "Tovar's Fenwick Campus is running in Bellhaven."
        self.assertEqual(self.name(text, self.tovar(), listed=["Fenwick Campus"]), ["Fenwick Campus"])

    def test_a_different_sites_name_is_not_used(self):
        text = "Tovar is running in Bellhaven. Its Fenwick Campus is running in Orrin."
        both = [self.tovar(), self.tovar("Orrin", "Fenwick Campus")]
        self.assertEqual(self.name(text, *both), ["Tovar Bellhaven", "Fenwick Campus"])
        # The model listed the other site but gave no entry for it.
        self.assertEqual(self.name(text, self.tovar(), listed=["Tovar Bellhaven", "Fenwick Campus"]),
                         ["Tovar Bellhaven"])

    def test_place_is_used_only_when_there_is_no_town(self):
        text = "Tovar is running by Heron Lake in Larch County, near Bellhaven."
        for town, place, wanted in (("", "Heron Lake", "Tovar Heron Lake"),
                                    ("", "Larch County", "Tovar Larch County"),
                                    ("Bellhaven", "Heron Lake", "Tovar Bellhaven"),
                                    ("Not There", "Heron Lake", "Tovar Heron Lake"),
                                    ("", "Swan Lake", "")):
            given = {**self.tovar(town), "place": place}
            self.assertEqual(self.name(text, given), [wanted])

    def test_confirmed_county_is_the_last_resort(self):
        text = "Tovar is running a data center in Larch County."
        given = self.tovar("")
        given["county"] = county("Larch", "in Larch County")
        self.assertEqual(self.name(text, given), ["Tovar Larch County"])
        given["county"]["site_is_in_it"] = False
        self.assertEqual(self.name(text, given), [""])

    def test_falls_back_when_no_facility_is_named(self):
        self.assertEqual(self.name("Tovar is running in Bellhaven.", self.tovar()),
                         ["Tovar Bellhaven"])


class Capacity(unittest.TestCase):
    PHASE, RUNNING, TOTAL = "phase being built", "running now", "full total"

    def test_picks_the_figure_that_matches_the_status(self):
        figures = [(self.PHASE, 40.0), (self.RUNNING, 25.0), (self.TOTAL, 160.0)]
        for status, wanted in (("operating", "25"), ("under_construction", "40"),
                               ("proposed", "160"), ("cancelled", "160"), ("", "")):
            self.assertEqual(pick_capacity(status, figures), wanted, status)

    def test_one_total_is_used_for_any_status(self):
        for status in ("operating", "under_construction", "proposed", "cancelled", ""):
            self.assertEqual(pick_capacity(status, [(self.TOTAL, 1200.0)]), "1200", status)

    def test_running_means_the_first_phase_when_nothing_runs_yet(self):
        figures = [(self.RUNNING, 25.0), (self.TOTAL, 160.0)]
        self.assertEqual(pick_capacity("under_construction", figures), "25")
        self.assertEqual(pick_capacity("proposed", figures), "160")

    def test_combined_total_is_blank_when_part_is_still_being_built(self):
        self.assertEqual(pick_capacity("operating", [(self.TOTAL, 160.0)], True), "")
        self.assertEqual(
            pick_capacity("operating", [(self.TOTAL, 160.0), (self.RUNNING, 25.0)], True), "25")

    def test_two_possible_matches_are_blank(self):
        self.assertEqual(pick_capacity("proposed", [(self.TOTAL, 160.0), (self.TOTAL, 90.0)]), "")
        self.assertEqual(pick_capacity("proposed", [(self.TOTAL, 160.0), (self.TOTAL, None)]), "")
        self.assertEqual(pick_capacity("proposed", [(self.TOTAL, 90.0), (self.TOTAL, 90.0)]), "90")

    def test_reads_exact_and_vague_sizes(self):
        for quote, wanted in (
                ("a 90 MW hall", {90: True}), ("a 90-megawatt hall", {90: True}),
                ("1.2 GW", {1200: True}), ("1,200 megawatts", {1200: True}),
                ("up to 300 MW", {300: True}), ("about 100 MW", {100: True}),
                ("at least 100 MW", {100: False}), ("more than 100 MW", {100: False}),
                ("less than 100 MW", {100: False}),
                ("100 MW or more", {100: False}), ("200 to 300 MW", {300: False}),
                ("between 200 and 300 MW", {300: False}),
                ("200 MW to 300 MW", {200: False, 300: False}),
                ("40 MW now and 90 MW later", {40: True, 90: True}),
                ("one megawatt of computing", {1: True}), ("ten 90 MW halls", {90: True}),
                ("grow the campus from 30 to 340 megawatts", {30: True, 340: True}),
                ("a range from 30 to 340 megawatts", {340: False}),
                ("90 acres", {})):
            self.assertEqual(stated_mw(quote), wanted, quote)

    def test_it_load_is_a_size_even_if_the_model_calls_it_a_supply(self):
        grid = "power from a utility or the grid"
        self.assertEqual(self.row("It has one megawatt of critical IT load.",
                                  mw("1", "It has one megawatt of critical IT load.", grid)), "1")
        self.assertEqual(self.row("It gets 90 MW of power.", mw("90", "It gets 90 MW of power.", grid)), "")

    def test_growth_gives_what_runs_now(self):
        text = "It is running. Tovar will expand it from 30 to 340 MW."
        figure = mw("340", "Tovar will expand it from 30 to 340 MW.")
        self.assertEqual(self.row(text, figure, status="operating"), "30")
        other = mw("340", "It would be big at 340 MW.")
        self.assertEqual(self.row(text + " It would be big at 340 MW.", other, status="operating"), "30")
        self.assertEqual(self.row(text, figure), "340")

    def test_power_supply_is_not_a_size(self):
        for quote in ("a 90 MW gas plant", "90 megawatts of on-site power generation",
                      "turbines that generate up to 90 MW", "a 90MW natural gas power plant",
                      "It has secured 90 MW of capacity.", "90 MW from the grid",
                      "90MW of capacity from local utility Lark Power", "a 90-megawatt transmission request",
                      "The plan is to provide up to 90 megawatts of power at the site.",
                      "a 90 MW natural gas power proposal", "a 90 MW renewable energy project",
                      "It may increase available power up to some 90 megawatts."):
            self.assertEqual(stated_mw(quote), {}, quote)
        for quote in ("a 90 MW data center", "It would use 90 megawatts of electricity.",
                      "It would draw about 90 megawatts of power.", "a 90 MW data center and gas plant",
                      "It will deliver up to 90 MW of data center capacity.",
                      "It secured approval for a 90 MW campus.", "It will provide 90 MW of computing."):
            self.assertEqual(stated_mw(quote), {90: True}, quote)
        self.assertEqual(stated_mw("90 MW of data center capacity from a new 75 MW gas plant"), {90: True})

    def row(self, text, *figures, status="proposed"):
        given = site("Bellhaven", "", "Tovar", stage(status, "Tovar"), figures)
        reply = reply_with([given], ["Tovar Bellhaven"])
        text = f"https://example.com/a1\nTovar in Bellhaven. {text}"
        return extract("a1", text, lambda *_: reply)[0][0]["capacity_mw"]

    def test_checks_the_number_against_the_quote(self):
        self.assertEqual(self.row("It is 1.2 GW.", mw("1200", "It is 1.2 GW.")), "1200")
        self.assertEqual(self.row("It is 1.2 GW.", mw("1.2", "It is 1.2 GW.")), "1200")
        self.assertEqual(self.row("It is 90 MW.", mw("95", "It is 90 MW.")), "")
        # The quote is real but has no size, so the script looks for the size in the article.
        self.assertEqual(self.row("It is big. It is 90 MW.", mw("90", "It is big.")), "90")
        self.assertEqual(self.row("It is big. It is 90 MW.", mw("95", "It is big.")), "")
        self.assertEqual(self.row("It is big. A 90 MW gas plant is near.", mw("90", "It is big.")), "")
        self.assertEqual(self.row("It is 90 MW.", mw("95", "It is 95 MW.")), "")
        self.assertEqual(self.row("It is 90 acres.", mw("90", "It is 90 acres.")), "")
        self.assertEqual(self.row("It needs at least 90 MW.", mw("90", "at least 90 MW")), "")

    def test_ignores_other_figures(self):
        text = "It is 90 MW. A 400 MW gas plant is next door."
        self.assertEqual(self.row(text, mw("90", "It is 90 MW."),
                                  mw("400", "A 400 MW gas plant", "other")), "90")
        self.assertEqual(self.row(text, mw("400", "A 400 MW gas plant", "other")), "")


class Status(unittest.TestCase):
    def status(self, text, given, running=""):
        reply = reply_with([site("Bellhaven", "", "Tovar", given, [mw("90", "90 MW")], running=running)])
        text = f"https://example.com/a1\n90 MW in Bellhaven for Tovar. {text}"
        return extract("a1", text, lambda *_: reply)[0][0]["status"]

    def test_on_hold_is_not_cancelled(self):
        text = "Tovar left. The plan is on hold."
        for before, wanted in (("proposed", "proposed"), ("under_construction",) * 2,
                               ("cancelled", ""), ("", "")):
            given = stage("cancelled", "Tovar left.", True, before)
            self.assertEqual(self.status(text, given), wanted, before)

    def test_cancelled_stands_when_the_article_does_not_say_on_hold(self):
        given = stage("cancelled", "Tovar withdrew its application.", True, "proposed")
        self.assertEqual(self.status("Tovar withdrew its application.", given), "cancelled")


    def test_one_real_piece_of_a_joined_quote_is_enough(self):
        text = "The hall now being built in Bellhaven is big. It rained."
        for quote, wanted in (
                ("The hall now being built in Bellhaven is big. ... Crews are pouring concrete.", "under_construction"),
                ("The hall is ... Crews are pouring concrete.", ""),
                ("Crews are pouring concrete in Bellhaven now.", "")):
            self.assertEqual(self.status(text, stage("under_construction", quote)), wanted, quote)

    def test_finished_is_not_running(self):
        text = "Tovar is building four halls. Two are complete and ready for servers."
        given = stage("under_construction", "Tovar is building four halls.")
        self.assertEqual(self.status(text, given, "Two are complete and ready for servers."),
                         "under_construction")

    def test_approved_is_proposed(self):
        for text in ("The council approved the plan.", "Tovar won final approval for its hall.",
                     "The county rezoned the land.", "The board voted to permit the hall."):
            for value in ("operating", "under_construction"):
                self.assertEqual(self.status(text, stage(value, text)), "proposed", text)
            self.assertEqual(self.status(text, stage("proposed", ""), running=text), "", text)
        self.assertEqual(self.status("It got approval.", stage("proposed: approved, but not being built yet",
                                                               "It got approval.")), "proposed")

    def test_approved_and_started_keeps_its_step(self):
        text = "Tovar began construction after the council approved the plan."
        self.assertEqual(self.status(text, stage("under_construction", text)), "under_construction")
        text = "The hall, approved last year, is now running."
        self.assertEqual(self.status(text, stage("operating", text)), "operating")

    def test_a_running_part_makes_the_site_operating(self):
        text = "Tovar plans to expand. The hall now holds servers for clients."
        given = stage("proposed", "Tovar plans to expand.")
        self.assertEqual(self.status(text, given), "proposed")
        self.assertEqual(self.status(text, given, "The hall now holds servers for clients."), "operating")
        self.assertEqual(self.status(text, given, "The hall now holds nothing."), "proposed")


class Subject(unittest.TestCase):
    TEXT = ("https://example.com/a1\nTovar has a plan in Bellhaven. Tovar has a plan in Orrin. "
            "Quillmark has a plan in Fenwick.")

    def names(self, *roles, covers="one site"):
        towns = (("Tovar", "Bellhaven"), ("Tovar", "Orrin"), ("Quillmark", "Fenwick"))
        sites = [site(town, "", name, stage("proposed", "has a plan"), why=why)
                 for (name, town), why in zip(towns, roles)]
        reply = reply_with(sites, [s["town"] for s in sites], covers)
        return [r["site"] for r in extract("a1", self.TEXT, lambda *_: reply)[0]]

    def test_keeps_only_the_site_the_article_is_about(self):
        self.assertEqual(self.names(MAIN, COMPANY, PASSING), ["Tovar Bellhaven"])
        self.assertEqual(self.names(MAIN, IN_TURN, PASSING), ["Tovar Bellhaven"])

    def test_keeps_every_site_a_roundup_reports_on(self):
        self.assertEqual(self.names(IN_TURN, IN_TURN, PASSING, covers="several sites in turn"),
                         ["Tovar Bellhaven", "Tovar Orrin"])
        self.assertEqual(self.names(MAIN, COMPANY, IN_TURN, covers="several sites in turn"),
                         ["Tovar Bellhaven", "Quillmark Fenwick"])

    def test_a_section_of_its_own_counts(self):
        for heading, wanted in (("## Data center plan in Fenwick", ["Tovar Bellhaven", "Quillmark Fenwick"]),
                                ("## Data center plan in Bellhaven", ["Tovar Bellhaven"]),
                                ("## Weather in Fenwick", ["Tovar Bellhaven"])):
            with unittest.mock.patch.object(self, "TEXT", self.TEXT + "\n\n" + heading + "\n\nMore."):
                self.assertEqual(self.names(MAIN, COMPANY, PASSING), wanted, heading)

    def test_only_background_gives_no_site(self):
        self.assertEqual(self.names(COMPANY, PASSING), [""])


class SharedCounty(unittest.TestCase):
    def county(self, text, shared, own=None):
        reply = reply_with([site("Bellhaven", "", "Tovar", stage("proposed", "has a plan"),
                                 county_=own)], shared=shared)
        text = f"https://example.com/a1\nTovar has a plan in Bellhaven. {text}"
        return extract("a1", text, lambda *_: reply)[0][0]["county"]

    def test_used_when_the_site_has_no_county_of_its_own(self):
        text = "Three data centers are planned in Larch County."
        self.assertEqual(self.county(text, ("Larch", text)), "Larch")
        self.assertEqual(self.county(text, ("Larch County", text)), "Larch")
        self.assertEqual(self.county(text, ("Birch", text)), "")
        self.assertEqual(self.county(text, ("Larch", "Larch County has three data centers.")), "")
        own = county("Alder", "one is in Alder County")
        self.assertEqual(self.county(text + " Only one is in Alder County.", ("Larch", text), own), "Alder")

    def test_a_site_in_two_counties_is_blank(self):
        own = county("Larch", "in Larch County")
        for text, wanted in (("The site is in Larch and Alder counties.", ""),
                             ("The campus is in Alder and Larch Counties.", ""),
                             ("Local news for Alder and Larch Counties.", "Larch")):
            self.assertEqual(self.county("It is in Larch County. " + text, ("", ""), own), wanted, text)


class Merge(unittest.TestCase):
    TEXT = ("https://example.com/a1\nTovar runs a 25 MW hall in Bellhaven, in Larch County. "
            "Tovar is building a 40 MW hall in Bellhaven. Quillmark has a plan in Bellhaven. "
            "Tovar has a plan in Orrin. The Fenwick Campus is full.")

    def rows(self, *sites):
        reply = reply_with(sites, [s["town"] for s in sites])
        return [(r["site"], r["status"], r["capacity_mw"], r["county"])
                for r in extract("a1", self.TEXT, lambda *_: reply)[0]]

    def test_same_developer_and_town_is_one_operating_site(self):
        running = site("Bellhaven", "Fenwick Campus", "Tovar", stage("operating", "Tovar runs"),
                       [mw("25", "a 25 MW hall", "running now")], county("Larch", "in Larch County"))
        building = site("Bellhaven", "", "Tovar", stage("under_construction", "Tovar is building"),
                        [mw("40", "a 40 MW hall", "phase being built")])
        wanted = [("Fenwick Campus", "operating", "25", "Larch")]
        self.assertEqual(self.rows(running, building), wanted)
        self.assertEqual(self.rows(building, running), wanted)

    def test_other_developer_or_town_stays_apart(self):
        rows = self.rows(site("Bellhaven", "", "Tovar", stage("operating", "Tovar runs")),
                         site("Bellhaven", "", "Quillmark", stage("proposed", "has a plan")),
                         site("Orrin", "", "Tovar", stage("proposed", "has a plan")))
        self.assertEqual([r[0] for r in rows],
                         ["Tovar Bellhaven", "Quillmark Bellhaven", "Tovar Orrin"])

    def test_partners_in_one_town_are_one_site(self):
        plan = stage("proposed", "has a plan")
        both = [site("Bellhaven", "", name, plan) for name in ("Tovar", "Quillmark")]
        self.assertEqual(len(self.rows(*both)), 2)
        with unittest.mock.patch.object(self, "TEXT", self.TEXT + " Quillmark and Tovar chose Bellhaven."):
            self.assertEqual([r[0] for r in self.rows(*both)], ["Tovar Bellhaven"])
            running = site("Bellhaven", "", "Tovar", stage("operating", "Tovar runs"), [mw("25", "a 25 MW hall")])
            self.assertEqual(self.rows(running, both[1])[0][1:3], ("operating", "25"))
            both[0]["project_name"], both[1]["project_name"] = "Fenwick Campus", "Bellhaven"
            self.assertEqual(len(self.rows(*both)), 2)

    def test_total_is_blank_when_the_site_is_running_but_the_news_is_a_plan(self):
        given = site("Bellhaven", "", "Tovar", stage("proposed", "Tovar has a plan"),
                     [mw("40", "a 40 MW hall")], running="Tovar runs a 25 MW hall")
        self.assertEqual(self.rows(given)[0][1:3], ("operating", ""))

    def test_drops_a_company_paired_with_a_town_it_is_never_named_near(self):
        far = self.TEXT + " It rained." * 80 + " Voters in Marsh End want new rules."
        given = site("Marsh End", "", "Tovar", stage("proposed", "has a plan"), why=IN_TURN)
        with unittest.mock.patch.object(self, "TEXT", far):
            self.assertEqual(self.rows(given)[0][0], "")
        with unittest.mock.patch.object(self, "TEXT", far + " Tovar has a plan there."):
            self.assertEqual(self.rows(given)[0][0], "Tovar Marsh End")

    def test_entries_with_no_town_or_developer_stay_apart(self):
        plan = stage("proposed", "has a plan")
        self.assertEqual(len(self.rows(site("Bellhaven", "", "", plan),
                                       site("Bellhaven", "", "", plan))), 2)


class Names(unittest.TestCase):
    TEXT = ("https://example.com/a1\nOdile Marsh owns the land in Bellhaven. "
            "Tovar has a plan for Orrin Industrial Park, off Fenwick Business Park.")

    def name(self, **given):
        reply = reply_with([site(status=stage("proposed", "has a plan"), **given)])
        return extract("a1", self.TEXT, lambda *_: reply)[0][0]["site"]

    def test_owner_is_not_the_developer(self):
        self.assertEqual(self.name(town="Bellhaven", developer="Odile Marsh",
                                   role="only owns the property"), "Unnamed Bellhaven")

    def test_a_county_is_not_a_town(self):
        text = "https://example.com/a1\nTovar has a plan for Sorrel Business Park in Alder County."
        for place, wanted in (("Sorrel Business Park", "Tovar Sorrel Business Park"),
                              ("", "Tovar Alder County")):
            reply = reply_with([site("Alder", "", "Tovar", stage("proposed", "has a plan"), place=place)])
            self.assertEqual(extract("a1", text, lambda *_: reply)[0][0]["site"], wanted)

    def test_park_is_a_place(self):
        self.assertEqual(self.name(town="", developer="Tovar",
                                   project_name="Orrin Industrial Park"), "Tovar Orrin Industrial Park")
        self.assertEqual(self.name(town="Bellhaven", developer="Tovar",
                                   project_name="Fenwick Business Park"), "Tovar Bellhaven")


class Run(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.articles = Path(folder.name) / "in"
        self.output = Path(folder.name) / "out"
        self.articles.mkdir()

    def go(self, *args, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return run(*args, **kwargs)

    def test_writes_the_csv_and_skips_set_aside_articles(self):
        for name in ("a1.txt", "a2.txt", "README.md"):
            (self.articles / name).write_text(ARTICLE, encoding="utf-8")
        (self.articles / "a2.txt").chmod(0)  # opening it would fail
        self.assertEqual(self.go(self.articles, self.output, {"a2"}, fake(site(status=BUILDING))), [])
        with open(self.output / "output.csv", newline="", encoding="utf-8") as f:
            self.assertEqual([r["article"] for r in csv.DictReader(f)], ["a1"])
        self.assertTrue((self.output / "raw" / "a1.json").is_file())

    def test_reports_a_bad_reply_and_carries_on(self):
        for name in ("a1.txt", "a2.txt"):
            (self.articles / name).write_text(ARTICLE + name, encoding="utf-8")
        good = fake(site(status=BUILDING))
        ask = lambda system, text: "not json" if "a1" in text else good(system, text)
        self.assertEqual(self.go(self.articles, self.output, set(), ask), ["a1"])

    def test_refuses_folders_inside_the_repo(self):
        (self.articles / "a1.txt").write_text(ARTICLE, encoding="utf-8")
        inside = REPO / "projects" / "site-extractor" / "out"
        with self.assertRaises(ValueError):
            self.go(self.articles, inside, set(), fake())
        with self.assertRaises(ValueError):
            self.go(inside, self.output, set(), fake())
        link = Path(self.articles.parent) / "link"
        link.symlink_to(REPO)
        with self.assertRaises(ValueError):
            self.go(self.articles, link / "out", set(), fake())
        self.assertFalse(inside.exists())


if __name__ == "__main__":
    unittest.main()
