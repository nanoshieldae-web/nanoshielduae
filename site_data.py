# -*- coding: utf-8 -*-
"""Content model for NanoShield UAE. Imported by build.py."""

# ---------------------------------------------------------------- icons
ICONS = {
 "shield-check": "<path d='M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z'/><path d='m9 12 2 2 4-4'/>",
 "shield": "<path d='M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z'/>",
 "check": "<path d='M20 6 9 17l-5-5'/>",
 "check-circle": "<circle cx='12' cy='12' r='10'/><path d='m9 12 2 2 4-4'/>",
 "check-big": "<path d='M21.8 10A10 10 0 1 1 17 3.34'/><path d='m9 11 3 3L22 4'/>",
 "arrow-right": "<path d='M5 12h14'/><path d='m13 6 6 6-6 6'/>",
 "arrow-up": "<path d='M12 19V5'/><path d='m6 11 6-6 6 6'/>",
 "chevron-right": "<path d='m9 18 6-6-6-6'/>",
 "chevron-left": "<path d='m15 18-6-6 6-6'/>",
 "chevron-down": "<path d='m6 9 6 6 6-6'/>",
 "x": "<path d='M18 6 6 18'/><path d='m6 6 12 12'/>",
 "phone": "<path d='M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z'/>",
 "mail": "<rect x='2' y='4' width='20' height='16' rx='2.5'/><path d='m22 7-10 5L2 7'/>",
 "map-pin": "<path d='M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z'/><circle cx='12' cy='10' r='3'/>",
 "clock": "<circle cx='12' cy='12' r='10'/><path d='M12 6v6l4 2'/>",
 "calendar": "<rect x='3' y='4' width='18' height='18' rx='2.5'/><path d='M16 2v4M8 2v4M3 10h18'/>",
 "sparkles": "<path d='m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3z'/><path d='M5 3v4M19 17v4M3 5h4M17 19h4'/>",
 "armchair": "<path d='M19 9V6a2 2 0 0 0-2-2H7a2 2 0 0 0-2 2v3'/><path d='M3 16a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-5a2 2 0 0 0-4 0v2H7v-2a2 2 0 0 0-4 0z'/><path d='M5 18v2M19 18v2'/>",
 "layers": "<path d='M12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83z'/><path d='m6.08 9.5-3.5 1.6a1 1 0 0 0 0 1.81l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9a1 1 0 0 0 0-1.83l-3.5-1.59'/><path d='m6.08 14.5-3.5 1.6a1 1 0 0 0 0 1.81l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9a1 1 0 0 0 0-1.83l-3.5-1.59'/>",
 "bed": "<path d='M2 4v16'/><path d='M2 8h18a2 2 0 0 1 2 2v10'/><path d='M2 17h20'/><path d='M6 8v9'/>",
 "utensils": "<path d='M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2'/><path d='M7 2v20'/><path d='M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3zm0 0v7'/>",
 "droplets": "<path d='M7 16.3c2.2 0 4-1.83 4-4.05 0-1.16-.57-2.26-1.71-3.19S7.29 6.75 7 5.3c-.29 1.45-1.14 2.84-2.29 3.76S3 11.1 3 12.25c0 2.22 1.8 4.05 4 4.05z'/><path d='M12.56 6.6A10.97 10.97 0 0 0 14 3.02c.5 2.5 2 4.9 4 6.5s3 3.5 3 5.5a6.98 6.98 0 0 1-11.91 4.97'/>",
 "leaf": "<path d='M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10z'/><path d='M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12'/>",
 "award": "<circle cx='12' cy='8' r='6'/><path d='M15.48 12.89 17 22l-5-3-5 3 1.52-9.11'/>",
 "users": "<path d='M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2'/><circle cx='9' cy='7' r='4'/><path d='M22 21v-2a4 4 0 0 0-3-3.87'/><path d='M16 3.13a4 4 0 0 1 0 7.75'/>",
 "star": "<path d='M11.53 2.3a.53.53 0 0 1 .95 0l2.31 4.68a2.12 2.12 0 0 0 1.59 1.16l5.17.75a.53.53 0 0 1 .29.9l-3.73 3.64a2.12 2.12 0 0 0-.61 1.87l.88 5.14a.53.53 0 0 1-.77.56l-4.62-2.43a2.12 2.12 0 0 0-1.97 0L6.4 21.01a.53.53 0 0 1-.77-.56l.88-5.14a2.12 2.12 0 0 0-.61-1.88L2.16 9.8a.53.53 0 0 1 .29-.9l5.17-.76A2.12 2.12 0 0 0 9.21 6.98z'/>",
 "quote": "<path d='M10 11H6a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v6a4 4 0 0 1-4 4'/><path d='M20 11h-4a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v6a4 4 0 0 1-4 4'/>",
 "zoom-in": "<circle cx='11' cy='11' r='8'/><path d='m21 21-4.3-4.3'/><path d='M11 8v6M8 11h6'/>",
 "menu": "<path d='M4 6h16M4 12h16M4 18h16'/>",
 "alert": "<path d='m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3'/><path d='M12 9v4M12 17h.01'/>",
 "info": "<circle cx='12' cy='12' r='10'/><path d='M12 16v-4M12 8h.01'/>",
 "upload": "<path d='M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4'/><path d='m17 8-5-5-5 5'/><path d='M12 3v12'/>",
 "target": "<circle cx='12' cy='12' r='10'/><circle cx='12' cy='12' r='6'/><circle cx='12' cy='12' r='2'/>",
 "eye": "<path d='M2.06 12.35a1 1 0 0 1 0-.7 10.75 10.75 0 0 1 19.88 0 1 1 0 0 1 0 .7 10.75 10.75 0 0 1-19.88 0'/><circle cx='12' cy='12' r='3'/>",
 "wind": "<path d='M12.8 19.6A2 2 0 1 0 14 16H2'/><path d='M17.5 8a2.5 2.5 0 1 1 2 4H2'/><path d='M9.8 4.4A2 2 0 1 1 11 8H2'/>",
 "message": "<path d='M7.9 20A9 9 0 1 0 4 16.1L2 22z'/>",
 "building": "<rect x='4' y='2' width='16' height='20' rx='2'/><path d='M9 22v-4h6v4'/><path d='M8 6h.01M16 6h.01M12 6h.01M12 10h.01M12 14h.01M16 10h.01M16 14h.01M8 10h.01M8 14h.01'/>",
 "home": "<path d='M3 10.5 12 3l9 7.5'/><path d='M5 9.5V21h14V9.5'/><path d='M9 21v-6h6v6'/>",
 "globe": "<circle cx='12' cy='12' r='10'/><path d='M2 12h20'/><path d='M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z'/>",
 "truck": "<path d='M14 18V6a1 1 0 0 0-1-1H3a1 1 0 0 0-1 1v11a1 1 0 0 0 1 1h2'/><path d='M14 9h4l3 3v5a1 1 0 0 1-1 1h-1'/><circle cx='7.5' cy='18.5' r='2'/><circle cx='17.5' cy='18.5' r='2'/>",
 "badge-check": "<path d='M3.85 8.62a4 4 0 0 1 4.78-4.77 4 4 0 0 1 6.74 0 4 4 0 0 1 4.78 4.78 4 4 0 0 1 0 6.74 4 4 0 0 1-4.77 4.78 4 4 0 0 1-6.75 0 4 4 0 0 1-4.78-4.77 4 4 0 0 1 0-6.76z'/><path d='m9 12 2 2 4-4'/>",
 "file-text": "<path d='M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5z'/><path d='M14 2v6h6'/><path d='M16 13H8M16 17H8M10 9H8'/>",
 "send": "<path d='M14.5 9.5 21 3'/><path d='M21 3l-6.5 18a.55.55 0 0 1-1 0L10 14l-7-3.5a.55.55 0 0 1 0-1z'/>",
 "instagram": "<rect x='2' y='2' width='20' height='20' rx='5'/><circle cx='12' cy='12' r='4'/><path d='M17.5 6.5h.01'/>",
 "facebook": "<path d='M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z'/>",
 "linkedin": "<path d='M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6z'/><rect x='2' y='9' width='4' height='12'/><circle cx='4' cy='4' r='2'/>",
 "tiktok": "<path d='M9 12a4 4 0 1 0 4 4V4a5 5 0 0 0 5 5'/>",
 "whatsapp": "<path d='M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.08-.3-.15-1.26-.46-2.39-1.48-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.87 1.21 3.07.15.2 2.1 3.2 5.08 4.49.7.3 1.26.49 1.69.62.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.17-1.42-.07-.12-.27-.2-.57-.34m-5.42 7.4h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.89 9.89-9.89 2.64 0 5.12 1.03 6.99 2.9a9.83 9.83 0 0 1 2.89 6.99c0 5.45-4.44 9.89-9.89 9.89m8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L0 24l6.3-1.65a11.88 11.88 0 0 0 5.69 1.45h.01c6.55 0 11.89-5.34 11.89-11.89 0-3.18-1.24-6.17-3.48-8.42z'/>",
}
# Only glyphs that are true solid marks get filled. Instagram, LinkedIn and
# TikTok are drawn as line icons in this set, so filling them turns them into blobs.
FILLED = {"whatsapp", "star", "facebook"}

def icon(name, cls="", sw="2"):
    filled = name in FILLED
    fill = "currentColor" if filled else "none"
    extra = "" if filled else f" stroke-width='{sw}' stroke='currentColor'"
    # Intrinsic width/height prevent unsized SVGs defaulting to 300x150 and
    # blowing out a layout. CSS rules refine the size wherever needed.
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="{fill}"{extra} width="18" height="18" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{ICONS[name]}</svg>')

# ---------------------------------------------------------------- navigation
NAV = [
    ("index.html", "Home", "Home"),
    ("about.html", "About", "About Us"),
    ("services.html", "Services", "Our Services"),
    ("gallery.html", "Gallery", "Gallery"),
    ("contact.html", "Contact", "Contact Us"),
]

FOOTER_NAV = [
    ("index.html", "Home"),
    ("about.html", "About Us"),
    ("services.html", "Our Services"),
    ("gallery.html", "Our Projects"),
    ("why-choose-us.html", "Why Choose Us"),
    ("contact.html", "Contact Us"),
    ("quote.html", "Request a Free Quote"),
]

# ---------------------------------------------------------------- services
SERVICES = [
{
 "slug": "sofa-cleaning",
 "name": "Sofa Cleaning",
 "icon": "armchair",
 "image": "service-sofa.jpg",
 "badge": "Most Requested",
 "short": "Deep fabric extraction that lifts embedded dust, body oils and everyday soiling from sofas, sectionals and armchairs.",
 "meta_title": "Professional Sofa Cleaning in the UAE | NanoShield",
 "meta_desc": "Professional sofa cleaning across the UAE. Deep fabric extraction, gentle pre-treatment and fast drying for sofas, sectionals and armchairs. Request a free quote.",
 "h1": "Sofa Cleaning That Restores the Way Your Living Room Feels",
 "lede": "Sofas collect more than dust. Every evening adds body oils, food particles, pet dander and fine grit that settles deep into the weave. Our sofa cleaning service is built to reach it — and to leave your fabric looking, feeling and smelling fresher.",
 "intro": [
   "We start by identifying the fabric and its condition, because a delicate viscose blend and a tightly woven polyester need very different handling. From there your technician selects the mildest effective pre-treatment, works it into the fibres, and extracts the loosened soiling with professional equipment.",
   "The result is an even, residue-free clean rather than a surface wipe-down. Armrests, seat cushions, back cushions, skirting and the crevices between them all receive individual attention, and we finish by grooming the pile so the fabric dries evenly.",
 ],
 "benefits": [
   ("Lifts what vacuuming leaves behind", "Professional extraction draws out embedded grit, oils and soiling that sit below the surface of the fabric."),
   ("Fresher indoor air", "Reducing accumulated dust and dander in upholstery supports a more comfortable home for allergy-sensitive households."),
   ("Fabric-appropriate method", "We test and adapt our approach to the weave, colour and condition of your sofa before we begin."),
   ("Even, natural finish", "Groomed pile and controlled moisture help the fabric dry evenly, without the patchy look of a rushed clean."),
 ],
 "process": [
   ("Fibre assessment", "We identify the fabric type, check colourfastness and note stains, wear or previous repairs before anything is applied."),
   ("Gentle pre-treatment", "Targeted pre-treatment is applied to arms, seats and heavily used areas to loosen oils and soiling."),
   ("Deep extraction", "Professional extraction equipment flushes and lifts the loosened soiling from the weave, section by section."),
   ("Grooming & inspection", "The pile is groomed for an even finish, air movement is set up to speed drying, and we walk you through the result."),
 ],
 "applications": ["Fabric sofas", "Sectionals & corner units", "Armchairs", "Dining chair seats", "Ottomans & benches", "Sofa cushions", "Bed heads & headboards", "Home cinemas & majlis seating"],
 "faqs": [
   ("How long does a sofa take to dry?", "Drying depends on the fabric, humidity and ventilation in the room. Most sofas are dry within a few hours, and we set up air movement before we leave to help the process along. Your technician will give you a realistic estimate for your specific fabric on the day."),
   ("Can you remove every stain?", "Many everyday stains respond very well to professional treatment, but some — particularly old dye-based, ink or sun-faded marks — may lighten rather than disappear. We will always tell you honestly what we expect before we begin."),
   ("Do I need to move my sofa?", "No. We work around your furniture and protect the surrounding floor as we go. If a piece needs to be shifted for access, we will ask first."),
 ],
},
{
 "slug": "fabric-upholstery-cleaning",
 "name": "Fabric & Upholstery Cleaning",
 "icon": "layers",
 "image": "service-upholstery.jpg",
 "badge": "Whole-Room Care",
 "short": "Curtains, dining chairs, headboards and soft furnishings cleaned with fabric-specific methods and careful moisture control.",
 "meta_title": "Fabric & Upholstery Cleaning in UAE | NanoShield UAE",
 "meta_desc": "Specialist fabric and upholstery cleaning in the UAE for curtains, dining chairs, headboards and furnishings. Fabric-tested, carefully dried.",
 "h1": "Fabric & Upholstery Cleaning for Every Soft Surface in Your Space",
 "lede": "The soft surfaces in a room work together — and they show wear together. Curtains hold dust and odours, dining chairs carry daily handling, and headboards collect weeks of unseen soiling. We clean them as a considered set, not as isolated jobs.",
 "intro": [
   "Fabrics differ enormously. Linen, velvet, chenille, cotton blends and blackout curtains each respond differently to moisture and agitation, so every item is assessed and tested before treatment. Where a fabric is delicate or the construction is fragile, we use lower-moisture methods that clean effectively with minimal wetting.",
   "We work methodically: dust and dry soiling first, targeted treatment for marks and high-contact areas, then extraction or steam as the fabric allows. Drying is managed with air movement and ventilation so curtains hang correctly and furniture is ready to use sooner.",
 ],
 "benefits": [
   ("One visit, whole room", "Sofas, chairs, curtains and headboards can be handled together so the finished room looks consistent."),
   ("Fabric-tested first", "Cleaning agents and methods are selected for the specific material, not a one-size-fits-all process."),
   ("Dust and odour reduction", "Removing accumulated soiling from curtains and soft furnishings noticeably freshens the whole room."),
   ("Careful moisture control", "Low-moisture options and managed drying protect delicate weaves and prevent water marks."),
 ],
 "process": [
   ("Survey & fabric test", "Each item is inspected and tested for colourfastness and construction before treatment is confirmed."),
   ("Dry soil removal", "Loose dust and dry soiling are removed first so the cleaning process is more effective."),
   ("Targeted treatment", "Marks, high-contact areas and odour sources are treated according to the fabric's tolerance."),
   ("Controlled drying", "Air movement and ventilation are arranged, and we check the finish with you before completion."),
 ],
 "applications": ["Curtains & drapes", "Dining chairs", "Office task chairs", "Headboards", "Blinds & Roman shades", "Cushions & throws", "Bench seating", "Reception & waiting-area seating"],
 "faqs": [
   ("Do you clean curtains on or off the rail?", "Where the fabric and fixing allow it, curtains can often be cleaned in place using low-moisture methods, which avoids the cost and disruption of taking them down. If your curtains need to be removed, we will explain why before starting."),
   ("Can you clean a single item?", "Yes. While combining items is often more efficient, we are happy to clean one armchair, one set of curtains or one headboard."),
   ("What about delicate or vintage fabrics?", "We assess these carefully and will recommend a conservative approach — or advise against cleaning — where the risk of damage outweighs the benefit."),
 ],
},
{
 "slug": "leather-cleaning",
 "name": "Leather Cleaning",
 "icon": "shield",
 "image": "service-leather.jpg",
 "badge": "Specialist Care",
 "short": "pH-balanced cleaning and conditioning that removes body oils and grime while supporting the suppleness of quality leather.",
 "meta_title": "Leather Sofa Cleaning & Conditioning UAE | NanoShield",
 "meta_desc": "Professional leather sofa cleaning in the UAE. Gentle pH-balanced cleaning and conditioning for quality leather. Request a free quote.",
 "h1": "Leather Cleaning & Conditioning with a Specialist's Touch",
 "lede": "Leather is skin. It dries, dulls and absorbs body oils where hands and clothing rest, and harsh household cleaners strip the finish that keeps it supple. Our approach cleans gently and then puts back what daily life takes out.",
 "intro": [
   "We begin by identifying the leather type — finished, semi-aniline, aniline, bonded or faux leather — because each needs a different level of care. Finished and pigmented leathers tolerate more than aniline hides, which are porous and require a very light touch.",
   "Cleaning is carried out with pH-appropriate products that lift oils and grime from the grain without stripping the surface. After cleaning, a conditioning step supports suppleness and helps the leather resist drying and cracking. Where appropriate, we discuss protective finishing as a separate, optional step.",
 ],
 "benefits": [
   ("Removes oils that dull the finish", "Body oils and everyday grime are lifted from the grain, restoring a cleaner, more even appearance."),
   ("Supports suppleness", "Conditioning after cleaning helps leather retain flexibility, especially in air-conditioned interiors."),
   ("Type-appropriate methods", "Aniline, semi-aniline, finished and faux leathers are each treated on their own terms."),
   ("Care advice you can use", "We leave you with simple, practical guidance for keeping leather in good condition between visits."),
 ],
 "process": [
   ("Leather identification", "We determine the leather type and finish, and check for cracking, fading or previous repairs."),
   ("Dry cleaning & dusting", "Loose dust and grit are removed from seams and crevices so they are not worked into the surface."),
   ("Gentle wet cleaning", "A pH-appropriate cleaner is applied sparingly and lifted away with soft cloths, section by section."),
   ("Conditioning & buffing", "Conditioner is worked in evenly and buffed to an even sheen, with care advice for the weeks ahead."),
 ],
 "applications": ["Leather sofas", "Leather armchairs", "Leather dining chairs", "Headboards", "Office seating", "Car interiors (on request)", "Ottomans", "Recliners"],
 "faqs": [
   ("Will cleaning remove scratches?", "Superficial scuffs on finished leather often improve noticeably with cleaning and conditioning. Deep scratches, cuts and colour loss are repair work rather than cleaning, and we will tell you honestly if that is what your leather needs."),
   ("How often should leather be cleaned?", "Households that use leather furniture daily usually benefit from professional cleaning and conditioning once or twice a year. Air-conditioned interiors can dry leather out faster, so regular conditioning is worthwhile."),
   ("Do you use products safe for aniline leather?", "Yes. Aniline and other porous leathers are treated with minimal moisture and products suited to unfinished hides. We assess the hide first and will decline a method that carries avoidable risk."),
 ],
},
{
 "slug": "mattress-cleaning",
 "name": "Mattress Cleaning",
 "icon": "bed",
 "image": "service-mattress.jpg",
 "badge": "Health Focused",
 "short": "Deep extraction and surface sanitising that help freshen the surface you spend a third of your life on.",
 "meta_title": "Mattress Cleaning & Sanitising UAE | NanoShield",
 "meta_desc": "Professional mattress cleaning in the UAE. Deep extraction, surface sanitising and odour treatment for a fresher night's sleep. Book a free assessment.",
 "h1": "Mattress Cleaning for a Fresher, More Comfortable Night's Sleep",
 "lede": "Most mattresses are never cleaned — only covered. Over months, sweat, skin cells, dust and dust mites settle into the surface layers, and no amount of fresh bedding changes what sits underneath.",
 "intro": [
   "Our mattress service begins with a thorough dry vacuum across the entire surface, including seams, tufting and the sides of the mattress. This removes loose dust and surface debris so the deeper clean can actually reach the fabric.",
   "Targeted treatment follows for marks, odour sources and high-contact zones. We then extract with professional equipment and control moisture carefully, because a mattress must be properly dry before it goes back into use. Surface sanitising is available as an additional step where appropriate for the fabric.",
 ],
 "benefits": [
   ("Significantly fresher surface", "Deep extraction removes accumulated sweat, dust and debris from the fabric you sleep on every night."),
   ("Odour reduction", "Targeted treatment addresses the sources of stale odour rather than masking them."),
   ("Suitable for allergy-sensitive homes", "A cleaner mattress surface reduces the dust and debris that can aggravate sensitivities."),
   ("Drying managed properly", "We control moisture and advise on airing time, so your mattress is genuinely ready before use."),
 ],
 "process": [
   ("Full-surface vacuuming", "Every panel, seam and tuft is vacuumed to remove loose dust and debris first."),
   ("Targeted treatment", "Marks, odour sources and high-contact areas receive appropriate, fabric-safe treatment."),
   ("Deep extraction", "Professional extraction lifts the loosened soiling from the surface layers of the mattress."),
   ("Drying & airing advice", "Moisture is controlled and we advise on airing, bedding and the best time to remake the bed."),
 ],
 "applications": ["King & queen mattresses", "Single mattresses", "Guest room mattresses", "Children's mattresses", "Pillows (on request)", "Mattress toppers", "Sofa beds", "Serviced apartments & rental turnovers"],
 "faqs": [
   ("How long before I can use the mattress again?", "Allow several hours of airing after cleaning. Your technician will tell you when the surface is dry enough to remake the bed — usually the same day, depending on humidity."),
   ("Can you clean both sides?", "Yes. Where the mattress construction allows, we treat both sides. Some mattresses are designed to be used on one side only, and we will follow the manufacturer's guidance."),
   ("Does cleaning help with dust mites?", "Thorough vacuuming and extraction significantly reduce the dust and debris that dust mites thrive on. We make no medical claims — if you have a diagnosed allergy, please follow your doctor's advice."),
 ],
},
{
 "slug": "kitchen-deep-cleaning",
 "name": "Kitchen Deep Cleaning",
 "icon": "utensils",
 "image": "service-kitchen.jpg",
 "badge": "Detail Driven",
 "short": "Degreasing and detailed cleaning of cabinets, worktops, appliances and extractor areas — the spaces routine cleaning misses.",
 "meta_title": "Kitchen Deep Cleaning Services in UAE | NanoShield",
 "meta_desc": "Professional kitchen deep cleaning across the UAE. Degreasing of cabinets, extractor hoods, appliances and worktops. One-off and periodic deep cleans.",
 "h1": "Kitchen Deep Cleaning That Reaches the Grease You Cannot See",
 "lede": "A kitchen can look clean and still carry a film of cooking grease on cabinet tops, behind handles and inside the extractor. Deep cleaning is about the surfaces you do not see during a normal wipe-down.",
 "intro": [
   "We work top to bottom and dry to wet, so loosened grease and dust never end up on a surface we have already cleaned. Cabinet exteriors, handles, splashbacks, worktops, sink areas and the extractor hood are degreased and detailed, and appliances are cleaned inside and out where access allows.",
   "Throughout, we use products appropriate to each surface — stainless steel, stone composites, painted cabinetry and glass all need different handling. Anything requiring dismantling or specialist servicing is flagged for you rather than forced.",
 ],
 "benefits": [
   ("Grease removed, not smeared", "Degreasing is done properly, including cabinet tops, extractor surrounds and handle edges."),
   ("A genuinely fresher kitchen", "Removing built-up grease and food residue reduces odours and the sticky film that attracts dust."),
   ("Surface-appropriate products", "Stone, stainless steel, painted wood and glass are each cleaned with suitable products."),
   ("Ideal before or after a move", "Popular for move-in, move-out, handover and end-of-tenancy preparation."),
 ],
 "process": [
   ("Walkthrough & priorities", "We agree the scope with you first — including any appliance interiors you want covered."),
   ("Dry dusting & de-cluttering", "Cobwebs, dust and loose debris are cleared from high and low areas before any liquid is used."),
   ("Degreasing & detailing", "Extractor, cabinetry, splashbacks, worktops, sink and appliance exteriors are degreased and detailed."),
   ("Final finish & check", "Surfaces are polished, floors are left clean, and we walk through the finished kitchen with you."),
 ],
 "applications": ["Villa & apartment kitchens", "Extractor hoods & filters", "Cabinets & drawers (exterior)", "Ovens & hobs (on request)", "Refrigerator exteriors & interiors", "Splashbacks & worktops", "Sink areas", "Move-in & handover cleaning"],
 "faqs": [
   ("Do you clean inside the oven and refrigerator?", "Yes, appliance interiors can be included. Because oven interiors and refrigerator cleaning add time and products, please mention them when requesting your quote so we can scope the visit correctly."),
   ("Will you dismantle the extractor hood?", "We clean accessible filters, surrounds and exterior surfaces. Where a unit needs dismantling or duct servicing, we will point this out rather than attempting work outside our scope."),
   ("Can you work around my kitchen contents?", "Yes. We clean around items that stay in place. If you would like cabinets emptied for a full interior clean, let us know in advance so we can plan the time."),
 ],
},
{
 "slug": "nano-coating",
 "name": "Nano Coating Solutions",
 "icon": "droplets",
 "image": "service-nano.jpg",
 "badge": "Surface Protection",
 "short": "An invisible protective layer for upholstery, leather, stone and hard surfaces — applied after cleaning, for longer-lasting protection.",
 "meta_title": "Nano Coating & Surface Protection UAE | NanoShield",
 "meta_desc": "Nano coating for upholstery, leather, stone and hard surfaces in the UAE. An invisible protective layer applied after professional cleaning. Ask about suitability.",
 "h1": "Nano Coating: Invisible Protection for the Surfaces You Live On",
 "lede": "Cleaning restores a surface. Protection helps it stay cleaner for longer. Nano coating is a very thin, transparent treatment applied to a clean surface to reduce how readily liquids, oils and everyday soiling bond to it.",
 "intro": [
   "Nano coatings work at a microscopic level. The treatment forms a transparent layer on the surface that makes it harder for liquids and oils to soak in, so spills sit on top for longer and daily soiling is easier to lift. Because the layer is extremely thin, it does not change the look, texture or breathability of the material when applied correctly.",
   "Preparation matters as much as the product. Coating is only applied to a surface that has been thoroughly cleaned, rinsed and fully dried, because trapped soil or moisture beneath the layer undermines the result. That is why we recommend coating as a step after professional cleaning, not instead of it. Coverage, longevity and suitability vary by material, and we will always discuss realistic expectations for your specific surface before application.",
 ],
 "benefits": [
   ("Easier day-to-day maintenance", "Treated surfaces generally release soiling more readily, which makes routine cleaning quicker."),
   ("More working time on spills", "Liquids bead and stay on the surface longer, giving you a better chance to blot before anything soaks in."),
   ("Applied after deep cleaning", "We only coat surfaces that are properly cleaned and dry, so the treatment can do its job."),
   ("Material-matched treatment", "Upholstery, leather, stone and hard surfaces each receive a coating suited to that material."),
 ],
 "process": [
   ("Suitability assessment", "We confirm the material, its condition and whether a coating is appropriate for it at all."),
   ("Deep clean & rinse", "The surface is professionally cleaned and rinsed so no cleaning residue is left behind."),
   ("Full dry-down", "The surface is allowed to dry completely — moisture beneath a coating prevents proper bonding."),
   ("Application & cure", "The coating is applied evenly and allowed to cure, with clear guidance on when the surface can be used."),
 ],
 "applications": ["Fabric sofas & upholstery", "Leather seating", "Dining chair fabrics", "Marble & stone worktops", "Glass & ceramic surfaces", "Mattress fabric (selected types)", "Car interiors (on request)", "High-touch furniture"],
 "faqs": [
   ("What exactly is nano coating?", "It is a transparent surface treatment applied in a very thin layer. It is designed to make the surface less receptive to liquids and oils, so spills and everyday soiling are easier to manage. It is a protective treatment, not a permanent barrier."),
   ("Does it make surfaces waterproof forever?", "No. Any coating has a working life that depends on the material, the product used and how heavily the surface is used. Wear, cleaning products and abrasion all affect longevity, and reapplication is typically needed at intervals."),
   ("Can it be applied to any surface?", "No. Some materials and finishes are unsuitable, and some are already protected by the manufacturer. We assess suitability first and will tell you honestly if a coating is unlikely to deliver worthwhile benefit."),
   ("Does it change how fabric feels or looks?", "When correctly applied, the coating is thin enough that appearance and texture should remain essentially unchanged. We always recommend testing a discreet area first, and we will do this with you on the day."),
 ],
},
]

# ---------------------------------------------------------------- shared FAQ
FAQS = [
 ("What cleaning services does NanoShield UAE provide?",
  "We provide sofa cleaning, fabric and upholstery cleaning, leather cleaning, mattress cleaning, kitchen deep cleaning and nano coating solutions. Each service is available for residential and commercial spaces, and we are happy to combine several services in a single visit."),
 ("Do you offer both residential and commercial services?",
  "Yes. We work in apartments, villas and townhouses as well as offices, clinics, hospitality units, serviced apartments and other commercial spaces. Commercial enquiries can be scoped around your operating hours to keep disruption to a minimum."),
 ("How can I request a quote?",
  "Use the Request a Free Quote form on our website, message us on WhatsApp, or email our team. Tell us the service, the number of items or rooms, and your location. We will come back to you with a clear quotation based on the scope you describe, and we can arrange an on-site assessment where the job calls for one."),
 ("Which UAE locations do you serve?",
  "We serve customers across the United Arab Emirates, including Abu Dhabi, Dubai, Sharjah, Ajman, Ras Al Khaimah, Fujairah and Umm Al Quwain. Availability in a specific building or community can vary, so please share your location and we will confirm coverage."),
 ("How do I book an appointment?",
  "Once you have a quotation you are happy with, choose a preferred date and time and we will confirm the booking with you. Weekend and evening slots may be available on request — tell us what suits you and we will do our best to accommodate it."),
 ("What is nano coating?",
  "Nano coating is an invisible, very thin protective treatment applied to a clean surface to reduce how easily liquids, oils and everyday soiling bond to it. It helps surfaces stay cleaner for longer and makes routine cleaning easier. Its suitability, coverage and longevity depend on the material, and we advise on realistic expectations before applying anything."),
 ("How can I contact your team?",
  "You can call or WhatsApp us, email our team, or use any of the forms on this website. We aim to respond to every enquiry promptly during business hours."),
 ("Do you bring your own equipment and products?",
  "Yes. Our technicians arrive with the professional equipment and products needed for the job. If anyone in your household has sensitivities or a known reaction to particular cleaning products, tell us when booking so we can plan accordingly."),
]

# ---------------------------------------------------------------- gallery
GALLERY_CATS = ["All", "Sofa Cleaning", "Mattress Cleaning", "Upholstery Cleaning", "Kitchen Cleaning", "Leather Restoration", "Nano Coating"]

GALLERY = [
 ("gallery-sofa-1.jpg", "Sofa Cleaning", "Fabric sofa, full extraction clean", "Residential", False),
 ("service-sofa.jpg", "Sofa Cleaning", "Cushion pre-treatment & extraction", "Residential", True),
 ("hero-technician.jpg", "Sofa Cleaning", "Sectional deep clean, living area", "Residential", False),
 ("service-mattress.jpg", "Mattress Cleaning", "King mattress deep clean", "Residential", False),
 ("service-upholstery.jpg", "Upholstery Cleaning", "Dining chair & curtain care", "Residential", False),
 ("about-interior.jpg", "Upholstery Cleaning", "Finished living space after upholstery care", "Residential", True),
 ("service-kitchen.jpg", "Kitchen Cleaning", "Kitchen deep clean & degreasing", "Residential", False),
 ("service-leather.jpg", "Leather Restoration", "Leather clean & conditioning", "Residential", False),
 ("service-nano.jpg", "Nano Coating", "Nano coating, stone worktop", "Residential", False),
 ("about-team.jpg", "Sofa Cleaning", "Our on-site team, ready for service", "Commercial", False),
]
