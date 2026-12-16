"""Single source for the reference list (APA 7). Each entry: (key, apa_text, bibtex).
Only sources whose existence was confirmed during the project are listed."""
REFS = [
("amrieh2016","Amrieh, E. A., Hamtini, T., & Aljarah, I. (2016). Mining educational data to predict student's academic performance using ensemble methods. *International Journal of Database Theory and Application, 9*(8), 119–136.",
 "@article{amrieh2016, author={Amrieh, Elaf Abu and Hamtini, Thair and Aljarah, Ibrahim}, title={Mining educational data to predict student's academic performance using ensemble methods}, journal={International Journal of Database Theory and Application}, volume={9}, number={8}, pages={119--136}, year={2016}}"),
("amrieh2016data","Amrieh, E. A., Hamtini, T., & Aljarah, I. (2016). *xAPI-Edu-Data* [Data set]. OpenML (dataset ID 43415). Licence CC BY-SA 4.0. https://www.openml.org/d/43415",
 "@misc{amrieh2016data, author={Amrieh, Elaf Abu and Hamtini, Thair and Aljarah, Ibrahim}, title={xAPI-Edu-Data}, howpublished={OpenML dataset 43415}, year={2016}, url={https://www.openml.org/d/43415}, note={CC BY-SA 4.0}}"),
("black1998","Black, P., & Wiliam, D. (1998). Assessment and classroom learning. *Assessment in Education: Principles, Policy & Practice, 5*(1), 7–74. https://doi.org/10.1080/0969595980050102",
 "@article{black1998, author={Black, Paul and Wiliam, Dylan}, title={Assessment and classroom learning}, journal={Assessment in Education}, volume={5}, number={1}, pages={7--74}, year={1998}, doi={10.1080/0969595980050102}}"),
("bonett2000","Bonett, D. G., & Wright, T. A. (2000). Sample size requirements for estimating Pearson, Kendall and Spearman correlations. *Psychometrika, 65*(1), 23–28. https://doi.org/10.1007/BF02294183",
 "@article{bonett2000, author={Bonett, Douglas G. and Wright, Thomas A.}, title={Sample size requirements for estimating Pearson, Kendall and Spearman correlations}, journal={Psychometrika}, volume={65}, number={1}, pages={23--28}, year={2000}, doi={10.1007/BF02294183}}"),
("brant1990","Brant, R. (1990). Assessing proportionality in the proportional odds model for ordinal logistic regression. *Biometrics, 46*(4), 1171–1178. https://doi.org/10.2307/2532457",
 "@article{brant1990, author={Brant, Rollin}, title={Assessing proportionality in the proportional odds model for ordinal logistic regression}, journal={Biometrics}, volume={46}, number={4}, pages={1171--1178}, year={1990}, doi={10.2307/2532457}}"),
("conijn2017","Conijn, R., Snijders, C., Kleingeld, A., & Matzat, U. (2017). Predicting student performance from LMS data: A comparison of 17 blended courses using Moodle LMS. *IEEE Transactions on Learning Technologies, 10*(1), 17–29. https://doi.org/10.1109/TLT.2016.2616312",
 "@article{conijn2017, author={Conijn, Rianne and Snijders, Chris and Kleingeld, Ad and Matzat, Uwe}, title={Predicting student performance from LMS data: A comparison of 17 blended courses using Moodle LMS}, journal={IEEE Transactions on Learning Technologies}, volume={10}, number={1}, pages={17--29}, year={2017}, doi={10.1109/TLT.2016.2616312}}"),
("fredricks2004","Fredricks, J. A., Blumenfeld, P. C., & Paris, A. H. (2004). School engagement: Potential of the concept, state of the evidence. *Review of Educational Research, 74*(1), 59–109. https://doi.org/10.3102/00346543074001059",
 "@article{fredricks2004, author={Fredricks, Jennifer A. and Blumenfeld, Phyllis C. and Paris, Alison H.}, title={School engagement: Potential of the concept, state of the evidence}, journal={Review of Educational Research}, volume={74}, number={1}, pages={59--109}, year={2004}, doi={10.3102/00346543074001059}}"),
("gasevic2016","Gašević, D., Dawson, S., Rogers, T., & Gašević, D. (2016). Learning analytics should not promote one size fits all: The effects of instructional conditions in predicting academic success. *The Internet and Higher Education, 28*, 68–84. https://doi.org/10.1016/j.iheduc.2015.10.002",
 "@article{gasevic2016, author={Ga{\\v{s}}evi{\\'c}, Dragan and Dawson, Shane and Rogers, Tim and Ga{\\v{s}}evi{\\'c}, Danijela}, title={Learning analytics should not promote one size fits all}, journal={The Internet and Higher Education}, volume={28}, pages={68--84}, year={2016}, doi={10.1016/j.iheduc.2015.10.002}}"),
("henrie2015","Henrie, C. R., Halverson, L. R., & Graham, C. R. (2015). Measuring student engagement in technology-mediated learning: A review. *Computers & Education, 90*, 36–53. https://doi.org/10.1016/j.compedu.2015.09.005",
 "@article{henrie2015, author={Henrie, Curtis R. and Halverson, Lisa R. and Graham, Charles R.}, title={Measuring student engagement in technology-mediated learning: A review}, journal={Computers \\& Education}, volume={90}, pages={36--53}, year={2015}, doi={10.1016/j.compedu.2015.09.005}}"),
("macfadyen2010","Macfadyen, L. P., & Dawson, S. (2010). Mining LMS data to develop an \"early warning system\" for educators: A proof of concept. *Computers & Education, 54*(2), 588–599. https://doi.org/10.1016/j.compedu.2009.09.008",
 "@article{macfadyen2010, author={Macfadyen, Leah P. and Dawson, Shane}, title={Mining LMS data to develop an early warning system for educators: A proof of concept}, journal={Computers \\& Education}, volume={54}, number={2}, pages={588--599}, year={2010}, doi={10.1016/j.compedu.2009.09.008}}"),
("siemens2011","Siemens, G., & Long, P. (2011). Penetrating the fog: Analytics in learning and education. *EDUCAUSE Review, 46*(5), 30–40.",
 "@article{siemens2011, author={Siemens, George and Long, Phil}, title={Penetrating the fog: Analytics in learning and education}, journal={EDUCAUSE Review}, volume={46}, number={5}, pages={30--40}, year={2011}}"),
("wasserstein2016","Wasserstein, R. L., & Lazar, N. A. (2016). The ASA's statement on p-values: Context, process, and purpose. *The American Statistician, 70*(2), 129–133. https://doi.org/10.1080/00031305.2016.1154108",
 "@article{wasserstein2016, author={Wasserstein, Ronald L. and Lazar, Nicole A.}, title={The ASA's statement on p-values: Context, process, and purpose}, journal={The American Statistician}, volume={70}, number={2}, pages={129--133}, year={2016}, doi={10.1080/00031305.2016.1154108}}"),
("zimmerman2002","Zimmerman, B. J. (2002). Becoming a self-regulated learner: An overview. *Theory Into Practice, 41*(2), 64–70. https://doi.org/10.1207/s15430421tip4102_2",
 "@article{zimmerman2002, author={Zimmerman, Barry J.}, title={Becoming a self-regulated learner: An overview}, journal={Theory Into Practice}, volume={41}, number={2}, pages={64--70}, year={2002}, doi={10.1207/s15430421tip4102_2}}"),
]
if __name__ == '__main__':
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    md = ['# References','','APA 7th edition. Existence, authors, journals and DOIs were checked against publisher or index records during the project. Page ranges follow those records.','']
    md += [f'- {a}' for _, a, _ in REFS]
    md += ['','Licence: CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/']
    (root/'references/references.md').write_text('\n'.join(md)+'\n')
    (root/'references/references.bib').write_text('\n\n'.join(b for *_, b in REFS)+'\n')
