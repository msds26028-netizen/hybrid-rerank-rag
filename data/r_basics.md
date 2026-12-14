# R Basics
R is a programming language designed for statistics and data visualisation, and RStudio is its most popular development environment.
Values are assigned with the arrow operator, for example x <- 5. The basic structures are vectors, created with c(), matrices, lists, factors for categorical data, and data frames for tables.
R indexing starts at 1, not 0 as in Python.
Packages are installed with install.packages() and loaded with library(). The tidyverse is a collection of packages that includes dplyr for data manipulation and ggplot2 for plotting.
dplyr provides verbs such as filter(), select(), mutate(), arrange(), group_by() and summarise(), usually chained with the pipe operator %>% or the native pipe |>.
ggplot2 builds plots in layers following the grammar of graphics: data, aesthetic mappings with aes(), and geometric objects such as geom_point() or geom_bar().
summary() gives descriptive statistics, and str() shows the structure of an object.
