SELECT TOP (1000) [Part_Number]
      ,[Name]
      ,[Color]
      ,[Quantity]
      ,[Set_Name]
      ,[Set_Number]
  FROM [Lego].[dbo].[spare_parts]

SELECT Part_Number, Name, Color, SUM(Quantity) FROM spare_parts 
GROUP BY Part_Number, Name, Color


SELECT Color, SUM(Quantity) FROM spare_parts 
GROUP BY Color


SELECT Part_Number, Name, Color, SUM(Quantity) FROM spare_parts 
GROUP BY Part_Number, Name, Color
HAVING Color LIKE '%Trans-Yellow%'


