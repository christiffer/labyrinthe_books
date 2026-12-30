#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file

= Appendix Four: Life Scales

Following is a list of tables detailing the life-points of non-human variants of the various druid classes. All details remain the same unless specifically listed as being different.

// Every table in data/life_scales/.
#each-file(yaml("../data/_files.yaml"), "life_scales", titled-table)
