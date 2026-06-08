{{ config(materialized='table') }}

SELECT DISTINCT
    sh,
    libelle_sh                              AS designation,
    CASE
        WHEN sh LIKE '871110%'              THEN '<=50CM3'
        WHEN sh LIKE '871120%'              THEN '50-250CM3'
        WHEN sh LIKE '871130%'              THEN '250-500CM3'
        WHEN sh LIKE '871140%'              THEN '500-800CM3'
        WHEN sh LIKE '871150%'              THEN '>800CM3'
        WHEN sh IN ('8703215100',
                    '8703218200')           THEN '<=1000CM3'
        WHEN sh = '8407312000'              THEN '<50CM3'
        ELSE NULL
    END                                     AS cylindree
FROM {{ ref('silver_importations_douanieres') }}
