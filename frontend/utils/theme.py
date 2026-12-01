"""
Shared styling and custom CSS injections for a modern, premium UI.
"""
import streamlit as st

def inject_custom_css():
    """Injects modern, polished CSS for cards, badges, hero sections, and buttons."""
    st.markdown(
        """
        <style>
        /* Modern fonts & base adjustments */
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        /* Hero Banner Container */
        .hero-container {
            position: relative;
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.90) 0%, rgba(30, 58, 138, 0.85) 100%),
                        url('https://images.unsplash.com/photo-1571003123894-1f0594d2b5d9?auto=format&fit=crop&w=1600&q=80') center/cover no-repeat;
            border-radius: 16px;
            padding: 48px 36px;
            color: #ffffff;
            margin-bottom: 32px;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.15), 0 8px 10px -6px rgba(0, 0, 0, 0.1);
        }
        
        .hero-title {
            font-size: 2.4rem;
            font-weight: 800;
            margin-bottom: 12px;
            letter-spacing: -0.02em;
            color: #ffffff !important;
        }
        
        .hero-subtitle {
            font-size: 1.15rem;
            font-weight: 400;
            color: #E2E8F0 !important;
            max-width: 650px;
            line-height: 1.6;
            margin-bottom: 24px;
        }

        /* Feature Badge Tiles */
        .feature-card {
            background: #ffffff;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 20px;
            text-align: left;
            transition: all 0.25s ease-in-out;
            box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05);
            height: 100%;
        }
        .feature-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 12px 20px -8px rgba(0, 0, 0, 0.12);
            border-color: #3B82F6;
        }
        .feature-icon {
            font-size: 1.8rem;
            margin-bottom: 10px;
            display: inline-block;
        }
        .feature-title {
            font-weight: 700;
            font-size: 1.05rem;
            color: #0F172A;
            margin-bottom: 6px;
        }
        .feature-desc {
            font-size: 0.88rem;
            color: #64748B;
            line-height: 1.5;
        }

        /* Modern Hotel Card */
        .hotel-card-container {
            background: #ffffff;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            overflow: hidden;
            transition: all 0.25s ease;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
            margin-bottom: 20px;
        }
        .hotel-card-container:hover {
            transform: translateY(-3px);
            box-shadow: 0 15px 30px -10px rgba(0, 0, 0, 0.12);
            border-color: #93C5FD;
        }
        
        .hotel-card-image {
            width: 100%;
            height: 200px;
            object-fit: cover;
            border-top-left-radius: 14px;
            border-top-right-radius: 14px;
        }

        .badge-city {
            background-color: #EFF6FF;
            color: #1D4ED8;
            font-size: 0.78rem;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 20px;
            display: inline-block;
            margin-bottom: 8px;
        }

        .badge-verified {
            background-color: #ECFDF5;
            color: #047857;
            font-size: 0.78rem;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 20px;
            display: inline-block;
            margin-left: 6px;
        }

        .price-tag {
            font-size: 1.4rem;
            font-weight: 800;
            color: #059669;
        }
        .price-period {
            font-size: 0.82rem;
            font-weight: 500;
            color: #64748B;
        }

        /* Amenities pills */
        .amenity-pill {
            display: inline-block;
            background: #F1F5F9;
            color: #475569;
            border-radius: 6px;
            padding: 3px 8px;
            font-size: 0.78rem;
            margin-right: 6px;
            margin-bottom: 6px;
        }

        /* Navbar pill */
        .nav-user-pill {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 24px;
            padding: 6px 14px;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            font-size: 0.9rem;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
