# add by frank
from flask import Blueprint, render_template

knowledge_bp = Blueprint(
    "knowledge",
    __name__
)
@knowledge_bp.route("/knowledge/traps")
def knowledge():

    trap_knowledge = [
        {
            "name":"Trapinator",
            "description":"The Trapinator is a humane rat trap used to control rats and protect native wildlife.",
            "apa":"APA: Towards Predator-Free Taranaki. (n.d.). Trapinator tip #2: Setting the trap [Video]. YouTube. https://www.youtube.com/watch?v=9GqCVKFdL0I.",
            "video":"videos/Trapinator.mp4"
        }, 
        {
            "name":"DOC150",
            "description":"The DOC150 trap is designed to control stoats and other small predators.",
            "apa":"APA: Predator Free NZ Trust. (n.d.). DOC 150 stoat trap [Video]. YouTube. https://www.youtube.com/watch?v=N_kBoF5RKSg.",
            "video":"videos/DOC150.mp4"
        },    
        {
            "name":"DOC 200",
            "description":"DOC200 traps are commonly used in predator control networks.",
            "apa":"APA: Predator Free NZ Trust. (n.d.). DOC 150 stoat trap [Video]. YouTube. https://www.youtube.com/watch?v=N_kBoF5RKSg.",
            "video":"videos/DOC200.mp4"
        },     
        {
            "name":"DOC250",
            "description":"DOC250 traps target possums and large mustelids.",
            "apa":"APA: Department of Conservation. (n.d.). How to use the DOC 250 trap [Video]. YouTube. https://www.youtube.com/watch?v=1YqFqcTqmfk.",
            "video":"videos/DOC250.mp4"
        },         
        {
            "name":"Flipping Timmy",
            "description":"Flipping Timmy is designed for humane possum control.",
            "apa":"APA: Predator Free NZ Trust. (n.d.). How to set a Flipping Timmy trap – Envirotools. (n.d.). Flipping Timmy possum trap overview [Video]. YouTube. https://www.youtube.com/watch?v=FeFSu5eI_KQ.",
            "video":"videos/Flipping Timmy.mp4"
        }, 
        {
            "name":"A24",
            "description":"The A24 is a self-resetting automatic predator trap.",
            "apa":"APA: Goodnature. (n.d.). Ever wondered how the Goodnature A24 trap works? [Video]. YouTube. https://www.youtube.com/shorts/jhgXwgk6tL4.",
            "video":"videos/A24.mp4"
        }, 
        
               
       
        {
            "name":"T-Rex Rat",
            "description":"T-Rex traps provide high-power rodent control.",
            "apa":"APA: Shawn Woods. (n.d.). Trapper mini-REX mouse trap in action: Full review [Video]. YouTube. https://www.youtube.com/watch?v=7-CK8S95IRk.",
            "video":"videos/T-Rex Rat Trap.mp4"
        },         
        {
            "name":"Victor",
            "description":"Victor traps are traditional snap traps used for rats.",
            "apa":"APA: Victor Pest. (n.d.). Victor easy set rat trap instructional video [Video]. YouTube. https://www.youtube.com/watch?v=UOEqsE8CEs8.",
            "video":"videos/Victor.mp4"
        }
    ]

    return render_template(
        "knowledge/trap_knowledge.html",
        trap_knowledge=trap_knowledge
    )
    
    
    
    
    
@knowledge_bp.route("/knowledge/species")
def species_knowledge():

    species_knowledge = [
        {
            "name":"Weasel",
            "description":"Weasels are small carnivorous predators that hunt mice, birds, and insects. They can threaten native wildlife despite their small size.",
            "apa":"APA: Wildlife Online. (n.d.). Weasel behaviour and habitat [Video]. YouTube. https://www.youtube.com/watch?v=-TMkZzzPZBU",
            "video":"videos/Weasel.mp4"
        },
        

        
        {
            "name":"Hedgehogs",
            "description":"Hedgehogs feed on insects but also eat native bird eggs and lizards, making them a threat to biodiversity.",
            "apa":"APA: BBC Earth. (n.d.). Hedgehog behaviour and ecology [Video]. YouTube. https://www.youtube.com/watch?v=EwXRsGS_LD0.",
            "video":"videos/Hedgehogs.mp4"
        },
        
        {
            "name":"Kiore Rat",
            "description":"Kiore are small rats introduced by early Māori settlers. They prey on seeds, insects, and native species..",
            "apa":"APA: BBC Earth. (n.d.). Hedgehog behaviour and ecology [Video]. YouTube. https://www.youtube.com/watch?v=EwXRsGS_LD0Brockie, B. (2009). Kiore stowaways [Video]. Te Ara – The Encyclopedia of New Zealand.",
            "video":"videos/Kiore Rat.mp4"
        },
        
        {
            "name":"Norway Rat",
            "description":"Norway rats are large ground-dwelling rats that prey on birds, eggs, and small animals.",
            "apa":"APA: National Geographic. (n.d.). Norway rat behaviour [Video]. YouTube. https://www.youtube.com/watch?v=DRqRnbV101Q.",
            "video":"videos/Norway Rat.mp4"
        },    
 
        {
            "name":"Possum",
            "description":"Possums damage native forests by eating leaves and also prey on bird eggs and insects. They are one of the major pests in New Zealand.",
            "apa":"APA: Wildlife World. (n.d.). Extraordinary animals: Brushtail possum [Video]. YouTube. https://www.youtube.com/watch?v=FgDtzRAtZlc.",
            "video":"videos/Possum.mp4"
        },
        {
            "name":"Ferret",
            "description":"Ferrets are larger mustelids that prey on rabbits, birds, and native species. They are considered a serious predator in New Zealand ecosystems.",
            "apa":"APA: Predator Free NZ Trust. (n.d.). Stoat behaviour and predator control [Video]. YouTube. https://www.youtube.com/watch?v=PhPxobsJORg.",
            "video":"videos/Ferret.mp4"
        },
        {
            "name":"Stoat",
            "description":"Stoats are highly effective predators that hunt birds, rodents, and rabbits. They are a major threat to native bird species such as kiwi.",
            "apa":"APA: Otago Peninsula Biodiversity Group. (n.d.). Trapinator possum trap – how to set and use [Video]. YouTube. https://www.youtube.com/watch?v=EX2Z_DVf0mM.",
            "video":"videos/stoat.mp4"
        },               
    ]

    return render_template(
        "knowledge/species_knowledge.html",
        species_knowledge=species_knowledge
    )
    
    
    
@knowledge_bp.route("/knowledge/linees")
def lines_knowledge():

    lines_knowledge = [
        {
            "name":"Bottle Lake",
            "description":"A popular forest park on the edge of Christchurch, Bottle Lake offers a mix of walking and cycling tracks through pine forests. It is especially well known for its extensive mountain biking trails. The park is also a great place for birdwatching and enjoying nature close to the city.",
            "images":[
                        "imgs/Bottle Lake1.jpg",
                        "imgs/Bottle Lake3.jpg"
                     ],
            "video":"videos/Bottle Lake.mp4"
        },
        

        
        {
            "name":"Waimakariri River",
            "description":"The Waimakariri River is a large braided river flowing from the Southern Alps to the Pacific Ocean. It is known for its wide gravel beds and scenic landscapes. The area is popular for fishing, walking, and outdoor recreation.",
            "images":[
                        "imgs/Waimakariri River1.jpg",
                        "imgs/Waimakariri River2.jpg"
                     ],            
            "video":"videos/Waimakariri River.mp4"
        },
        
        {
            "name":"Bridle Path Walk",
            "description":"The Bridle Path Walk is a historic trail connecting Christchurch and Lyttelton. It offers a steady climb with rewarding panoramic views of the harbour and surrounding hills. This route was originally used by early settlers traveling between the port and the city.",
            "images":[
                        "imgs/Bridle Path Walk1.jpg",
                        "imgs/Bridle Path Walk2.jpg"
                     ], 
            "video":"videos/Bridle Path Walk.mp4"
        },
        
        {
            "name":"Travis Nature Heritage Park",
            "description":"Travis Wetland is the largest freshwater wetland in Christchurch. It features boardwalks and walking tracks through native plants and wildlife habitats. The park is ideal for birdwatching and learning about local ecosystems.",
            "images":[
                        "imgs/Travis Nature Heritage Park1.jpg",
                        "imgs/Travis Nature Heritage Park2.jpg"
                     ], 
            "video":"videos/Travis Nature Heritage Park.mp4"
        },    
 
        {
            "name":"Godley Head Walkway",
            "description":"Godley Head Walkway is a scenic coastal track with stunning ocean views and dramatic cliffs. Along the way, visitors can explore historic World War II gun emplacements. It is a great spot for walking, photography, and enjoying the coastal landscape.",
            "images":[
                        "imgs/Godley Head Walkway1.jpg",
                        "imgs/Godley Head Walkway2.jpg"
                     ], 
            "video":"videos/Godley Head Walkway.mp4"
        },
                
    ]

    return render_template(
        "knowledge/lines_knowledge.html",
        lines_knowledge=lines_knowledge
    )