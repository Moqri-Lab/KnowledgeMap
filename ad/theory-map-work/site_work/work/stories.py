import sys,json; sys.path.insert(0,'.')
from patchlib import *
pre,G,post,raw=load(); D=G['APOE4']
S={
"8040342":"The first pictures. Under the electron microscope, apoE4 mixed with an Aβ fragment gives a dense mesh of thin fibrils within days; apoE3 gives far fewer. The result is images only, with no counts.",
"7969426":"Does apoE make Aβ clump? Counting filaments, purified apoE raises Aβ42 filament formation 10 to 20 times: apoE4 most, apoE2 least. Adding apoE2 to apoE4 holds it back.",
"7977635":"A second lab, a second method. A dye that reports fibrils rises fastest with apoE4, slower with apoE3 and slowest with Aβ alone. The gap is in speed: by day 10 the two are close.",
"7534068":"And again. ApoE speeds Aβ fibril formation in the test tube, apoE4 more than apoE3.",
"9057828":"Seen from the other side. ApoE2 and apoE3 bind an Aβ fragment and hold back its aggregation; apoE4 does not.",
"10338292":"Cells enter. ApoE2 and apoE3 help cells take up Aβ through the receptor LRP more than apoE4 does.",
"10194381":"With metals, at lower concentrations. Aggregation of Aβ set off by metals is highest with apoE4.",
"11523796":"A first hint at supply. ApoE4 inside cells changes how the precursor protein matures and induces Aβ production; apoE3 does so only when forced into the same compartment.",
"11553277":"Astrocytes and neurons together. ApoE4 astrocytes in contact with neurons raise the neurons' Aβ production; apoE2 astrocytes protect.",
"12000192":"Starting, not growing. Amyloid forms faster with apoE4 than apoE3, but neither changes how fast existing fibrils grow.",
"15225622":"From the aged brain. Nerve-ending membranes from old apoE4 mice, rich in the lipid GM1, speed Aβ aggregation more than those from apoE3 mice.",
"16344478":"Supply, with a condition. Lipid-poor apoE4 raises Aβ production about twice as much as apoE3, by driving recycling of the precursor protein. On lipoprotein particles, the form apoE takes in the brain, the two are equal.",
"17428983":"A receptor for the supply route. Lipid-free apoE drives the precursor protein and its cutting enzyme into the cell through the receptor ApoER2, and Aβ rises: most with apoE4.",
"19033669":"The exit to blood slows. In living mice, 24% of Aβ40 bound to apoE4 crosses the blood-brain barrier in 90 minutes, against 38% bound to apoE2; it is shifted from a fast receptor (LRP1) to a slow one (VLDLR).",
"19295164":"Immune cells do the work. Macrophages carrying apoE2 break down about half of deposited Aβ in two days, those with apoE3 about a fifth, and those with apoE4 almost none.",
"21593558":"A new partner. With the protein TMCC2, apoE4 raises Aβ production more than apoE3.",
"21715678":"Removal, not supply, in living mice. Aβ stays in brain fluid longest with apoE4 (half-life 1.1 hours, against 0.7 with apoE3 and 0.6 with apoE2), while the rate at which Aβ is made is the same. Which exit is slower is not identified.",
"22848551":"The drains clog. Ten minutes after injection, Aβ leaves more deposits along artery walls in apoE4 mice than in apoE3 mice. The speed of drainage itself was not measured.",
"23100439":"Smaller clumps. ApoE raises soluble Aβ oligomers in the order apoE2, apoE3, apoE4, and Alzheimer brains with two copies of APOE4 hold 2.7 times more soluble Aβ at the same plaque load.",
"25207746":"The first result against. With Aβ40, apoE slows aggregation, and apoE4 slows it most; with Aβ42 the variants barely differ. The authors suggest apoE4 holds Aβ in small, soluble clumps.",
"25482438":"Against the uptake claim. Through the receptor LR11, cells take up most Aβ with apoE4, then apoE3, then apoE2.",
"25918154":"A failure to hold back. ApoE2 and apoE3 keep Aβ in a pre-fibril state for longer; apoE4 lets fibrils form almost as fast as with no apoE. With lipid-carrying apoE the gap nearly closes.",
"26923027":"Astrocytes too. ApoE4 astrocytes clear Aβ plaques less well than apoE3 astrocytes, and their internal recycling (autophagy) runs slower.",
"28111074":"Supply returns in human neurons. Added apoE switches on a signalling chain that raises the precursor protein and Aβ: apoE4 most, apoE2 least. The effect disappears when the neurons are grown with glia.",
"29743204":"Supply again. ApoE on lipoprotein particles raises the cutting enzyme BACE1 and Aβ production: apoE4 at least as much as apoE3, apoE2 least.",
"29946028":"A receptor trapped inside. ApoE4 astrocytes have over-acid sorting compartments that hold the receptor LRP1 inside the cell, and they take up less than half as much Aβ as apoE3 astrocytes.",
"30340601":"Vessel cells. Pericytes clear aggregated Aβ42 through LRP1 with the help of apoE; lipid-carrying apoE3 restores the clearance, apoE4 does not.",
"34450034":"Supply, through cholesterol. Medium from human APOE4 astrocytes carries more cholesterol and raises Aβ42 output from neurons; Aβ40 is unchanged.",
"36582176":"Against the supply claim. Cells with apoE4 have lower Aβ and a less active cutting enzyme (γ-secretase) than cells with apoE3.",
"39394110":"A human barrier in a dish. Added apoE3 and apoE2 speed Aβ across lab-grown barrier cells; added apoE4 does not. Cells that make their own apoE4 or apoE3 transport alike.",
"40164781":"Microglia. Cells carrying APOE2 and APOE3 cut plaque area by a half and a third; cells carrying APOE4 do not, and their internal recycling (autophagy) runs slower.",
}
onmap=[p[0] for p in D['P'] if p[10]!=2]; assert set(onmap)==set(S), set(onmap)^set(S)
D['stories'].update(S)
D['phases']=[[1994,1,"In the test tube","Purified apoE is mixed with synthetic Aβ at high concentration. In each of the first four papers apoE4 gives more fibrils, or gives them sooner, than apoE3."],
 [1997,1,"Other steps enter","Aggregation work continues, and cells are brought in. ApoE4 is tied to less uptake of Aβ and, for the first time, to more production."],
 [2005,1,"Production against removal","Cell studies say apoE4 raises production; mouse studies say it slows removal. The one study that measures both in living mice finds slower removal and no change in production."],
 [2014,1,"Qualifications and cell types","The first results against a route appear, the lipid state of apoE turns out to matter, and work moves to named cells: astrocytes, pericytes and human neurons."],
 [2021,1,"Human stem-cell models","Astrocytes, barrier cells and microglia grown from human stem cells, or carrying human APOE, are compared by genotype."]]
a=post.index("The line on the left of each entry is the readers' one-line result"); b=post.index("</p>",a)
post=post[:a]+"The line on the left of each entry is a short account of the result, written from the full text where the paper was read in full and from the abstract otherwise."+post[b:]
save(pre,G,post); print('ok',len(S))
