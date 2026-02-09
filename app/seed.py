from app.database import engine, SessionLocal, Base
from app.models import Product


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    db.query(Product).delete()

    products = [
        Product(name="Cherry Blossom Earrings", description="Delicate pink petal earrings with gold-plated hooks. Lightweight and perfect for spring.", price=24.99, category="Accessories", stock=45, image_url="https://images.unsplash.com/photo-1609149786017-e674eeb08209?w=400&fit=crop"),
        Product(name="Sakura Hair Pin Set", description="Set of 3 hand-painted cherry blossom hair pins. Each one is slightly unique.", price=16.50, category="Accessories", stock=60, image_url="https://images.unsplash.com/photo-1567238913718-4ac29ec59d2c?w=400&fit=crop"),
        Product(name="Koi Pond Bracelet", description="Handmade beaded bracelet with koi fish charm and pink crystal accents.", price=19.99, category="Accessories", stock=30, image_url="https://images.unsplash.com/photo-1519431458145-1ca3d5ccd68e?w=400&fit=crop"),
        Product(name="Sakura Scented Candle", description="Soy wax candle with cherry blossom and vanilla fragrance. Burns for 40+ hours.", price=18.50, category="Home", stock=80, image_url="https://images.unsplash.com/photo-1643734246311-054654319bac?w=400&fit=crop"),
        Product(name="Koi Pond Tea Set", description="Ceramic tea set for two with hand-painted koi fish design. Includes pot and 2 cups.", price=45.00, category="Home", stock=20, image_url="https://images.unsplash.com/photo-1613641014814-498411d28156?w=400&fit=crop"),
        Product(name="Blossom Wind Chime", description="Ceramic wind chime with sakura petal shapes. Produces a soft, calming tone.", price=22.00, category="Home", stock=35, image_url="https://images.unsplash.com/photo-1544003903-e6e8889d67c1?w=400&fit=crop"),
        Product(name="Tatami Floor Cushion", description="Round floor cushion with cherry blossom embroidery. Perfect for meditation or reading.", price=34.99, category="Home", stock=25, image_url="https://images.unsplash.com/photo-1581234341980-1f2336f27d02?w=400&fit=crop"),
        Product(name="Pink Kimono Robe", description="Lightweight cotton kimono robe with all-over cherry blossom print. One size fits most.", price=89.99, category="Apparel", stock=15, image_url="https://images.unsplash.com/photo-1578637748863-5a30179496b2?w=400&fit=crop"),
        Product(name="Sakura Embroidered Tee", description="Soft cotton t-shirt with minimalist sakura branch embroidery on the chest.", price=32.00, category="Apparel", stock=50, image_url="https://images.unsplash.com/photo-1581655353564-df123a1eb820?w=400&fit=crop"),
        Product(name="Petal Pink Tote Bag", description="Canvas tote with watercolor cherry blossom print. Sturdy enough for daily use.", price=28.00, category="Apparel", stock=40, image_url="https://images.unsplash.com/photo-1596027473180-a9cd09320f80?w=400&fit=crop"),
        Product(name="Blossom Print Notebook", description="A5 hardcover notebook with sakura cover art. 200 lined pages, lay-flat binding.", price=12.00, category="Stationery", stock=100, image_url="https://images.unsplash.com/photo-1661964360828-fecda0d959cc?w=400&fit=crop"),
        Product(name="Sakura Washi Tape Set", description="Set of 5 rolls of cherry blossom themed washi tape in various pink shades.", price=9.99, category="Stationery", stock=75, image_url="https://images.unsplash.com/photo-1511285547760-79b561563b35?w=400&fit=crop"),
        Product(name="Ink Brush Pen Set", description="Traditional Japanese brush pen set with 4 pens. Great for calligraphy or sketching.", price=15.00, category="Stationery", stock=55, image_url="https://images.unsplash.com/photo-1509652839609-d94a8ad572db?w=400&fit=crop"),
        Product(name="Hanami Picnic Blanket", description="Water-resistant picnic blanket with sakura pattern. Folds into a compact carry bag.", price=38.00, category="Home", stock=20, image_url="https://images.unsplash.com/photo-1649427859443-0488a3f31e47?w=400&fit=crop"),
    ]

    db.add_all(products)
    db.commit()
    db.close()
    print(f"Seeded {len(products)} products.")


if __name__ == "__main__":
    seed()
