// Q1_geo_prioritization — Power Query (M) for the four dashboard tables.
// 1. Create a text parameter named DataFolder (Home > Manage Parameters > New Parameter)
//    whose value is the folder holding the CSVs, ending with a path separator, e.g.
//    C:\Users\me\PD_CDC\outputs\powerbi\
// 2. For each table below: Home > New Source > Blank Query > Advanced Editor, paste the
//    block (without the "// ---- name ----" line) and rename the query to the name shown.

// ---- Q1_geo_prioritization_states ----
let
    Source = Csv.Document(File.Contents(DataFolder & "Q1_geo_prioritization_states.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"scope", type text}, {"scope_label", type text}, {"state", type text}, {"state_abbr", type text},
        {"map_location", type text}, {"tier", type text}, {"action", type text}, {"action_order", Int64.Type},
        {"action_color", type text}, {"action_font_color", type text}, {"priority_rank", Int64.Type},
        {"is_priority", type logical}, {"is_investigate_first", type logical}, {"deaths", Int64.Type},
        {"rate", type number}, {"rate_lcl", type number}, {"rate_ucl", type number}, {"rest_rate", type number},
        {"rate_ratio", type number}, {"rr_lcl", type number}, {"rr_ucl", type number},
        {"excess_pct", type number}, {"excess_lcl_pct", type number}, {"excess_ucl_pct", type number},
        {"excess_label", type text}, {"q", type number}, {"years_above", Int64.Type}, {"years_label", type text},
        {"context_flag", type text}, {"uc_tier", type text}, {"chk_specific", type logical},
        {"chk_underlying", type logical}, {"chk_model", type logical}, {"chk_specific_mark", type text},
        {"chk_underlying_mark", type text}, {"chk_model_mark", type text}, {"n_checks", Int64.Type},
        {"p_rr_ge_threshold", type number}, {"p_female", type number}, {"p_male", type number},
        {"p_sexes_label", type text}, {"caveat", type text}}, "en-US")
in
    Typed

// ---- Q1_geo_prioritization_kpis ----
let
    Source = Csv.Document(File.Contents(DataFolder & "Q1_geo_prioritization_kpis.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"scope", type text}, {"scope_label", type text}, {"us_rate", type number}, {"us_deaths", Int64.Type},
        {"n_priority", Int64.Type}, {"n_investigate_first", Int64.Type}, {"investigate_first_deaths", Int64.Type},
        {"investigate_first_share_pct", type number}}, "en-US")
in
    Typed

// ---- Q1_geo_prioritization_scope ----
let
    Source = Csv.Document(File.Contents(DataFolder & "Q1_geo_prioritization_scope.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"scope", type text}, {"scope_label", type text}, {"scope_order", Int64.Type},
        {"title", type text}, {"subtitle", type text}}, "en-US")
in
    Typed

// ---- Q1_geo_prioritization_actions ----
let
    Source = Csv.Document(File.Contents(DataFolder & "Q1_geo_prioritization_actions.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"action", type text}, {"action_order", Int64.Type}, {"action_color", type text},
        {"font_color", type text}, {"rule", type text}}, "en-US")
in
    Typed
