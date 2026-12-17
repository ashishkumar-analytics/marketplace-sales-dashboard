// ============================================================
// fact_returns : Power Query (Transform data > Advanced Editor)
// The portal returns report has the order ID and the return date,
// but not the order date, portal or ship-to state. This query looks
// them up from the orders file, so returns are counted on the
// original order date and can be split by state.
//
// DataFolder is a text parameter holding the data folder path,
// ending with a backslash, e.g. C:\PowerBI\marketplace-sales-dashboard\data\
// ============================================================
let
    Source = Csv.Document(
        File.Contents(DataFolder & "fact_returns.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(
        Promoted,
        {
            {"return_id", type text}, {"order_id", type text}, {"sku", type text},
            {"return_date", type date}, {"return_qty", Int64.Type},
            {"refund_amount", type number}, {"reason", type text}
        },
        "en-US"
    ),
    Orders = Table.PromoteHeaders(
        Csv.Document(
            File.Contents(DataFolder & "fact_orders.csv"),
            [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
        ),
        [PromoteAllScalars = true]
    ),
    OrderKeys = Table.TransformColumnTypes(
        Table.SelectColumns(Orders, {"order_id", "order_date", "portal", "ship_state"}),
        {{"order_id", type text}, {"order_date", type date}, {"portal", type text}, {"ship_state", type text}},
        "en-US"
    ),
    Merged = Table.NestedJoin(Typed, {"order_id"}, OrderKeys, {"order_id"}, "o", JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(
        Merged, "o",
        {"order_date", "portal", "ship_state"},
        {"order_date", "portal", "ship_state"}
    )
in
    Expanded
