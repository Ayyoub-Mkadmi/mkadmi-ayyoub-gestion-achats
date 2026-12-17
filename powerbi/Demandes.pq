let
  Source = Csv.Document(File.Contents(CheminCSV),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Dates = Table.ReplaceValue(Entetes,"",null,Replacer.ReplaceValue,{"DueOn"}),
  Types = Table.TransformColumnTypes(Dates,{{"CreatedOn",type date},{"DueOn",type date},{"UnitCost",Currency.Type},{"Amount",Currency.Type},{"Qty",type number}}, "en-GB")
in Types
