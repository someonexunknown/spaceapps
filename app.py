import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="NASA Bioscience Explorer",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"  # Hide the sidebar by default
)

# Load data
@st.cache_data
def load_data():
    try:
        df = pd.read_csv('data/SB_publication_PMC.csv')
        if df.empty:
            st.error("No data found in the CSV file.")
            return pd.DataFrame()
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return pd.DataFrame()
    
    # Simple categorization based on title keywords
    def categorize_topic(title):
        title_lower = title.lower()
        if any(word in title_lower for word in ['bone', 'skeletal', 'oste']):
            return 'Bone Health'
        elif any(word in title_lower for word in ['muscle', 'atrophy']):
            return 'Muscle Physiology'
        elif any(word in title_lower for word in ['immune', 'infection', 'microbiome']):
            return 'Immune System'
        elif any(word in title_lower for word in ['plant', 'arabidopsis', 'root']):
            return 'Plant Biology'
        elif any(word in title_lower for word in ['radiation', 'dna', 'genomic']):
            return 'Radiation Effects'
        elif any(word in title_lower for word in ['microgravity', 'gravity']):
            return 'Microgravity Adaptation'
        else:
            return 'Other'
    
    def detect_organism(title):
        title_lower = title.lower()
        if 'mouse' in title_lower or 'mice' in title_lower:
            return 'Mouse'
        elif 'arabidopsis' in title_lower:
            return 'Arabidopsis'
        elif 'drosophila' in title_lower:
            return 'Drosophila'
        elif 'human' in title_lower or 'astronaut' in title_lower:
            return 'Human'
        elif 'rat' in title_lower:
            return 'Rat'
        else:
            return 'Various'
    
    df['topic'] = df['Title'].apply(categorize_topic)
    df['organism'] = df['Title'].apply(detect_organism)
    
    return df

def main():
    st.title("🚀 NASA Bioscience Explorer")
    st.markdown("Explore 608 NASA life sciences publications")
    
    # Load data
    df = load_data()
    
    # Create header section with filters
    st.markdown("### 🔍 Search and Filter Publications")
    
    # Create three columns for filters and search
    search_col, topic_col, organism_col = st.columns([1, 1, 1])
    
    with search_col:
        search_term = st.text_input("Search publications:", placeholder="Enter keywords...")
    
    with topic_col:
        topics = st.multiselect(
            "Research Topics:",
            options=df['topic'].unique(),
            default=[]  # Empty by default
        )
    
    with organism_col:
        organisms = st.multiselect(
            "Organisms:",
            options=df['organism'].unique(),
            default=[]  # Empty by default
        )
    
    # Add a visual separator
    st.markdown("---")
    
    # Apply filters
    filtered_df = df.copy()  # Start with all data
    if topics:  # Only filter if topics are selected
        filtered_df = filtered_df[filtered_df['topic'].isin(topics)]
    if organisms:  # Only filter if organisms are selected
        filtered_df = filtered_df[filtered_df['organism'].isin(organisms)]
    
    if search_term:
        # Split search terms and create a combined search mask
        search_terms = search_term.lower().split()
        search_mask = pd.Series(True, index=filtered_df.index)
        for term in search_terms:
            term_mask = (
                filtered_df['Title'].str.lower().str.contains(term, na=False) |
                filtered_df['topic'].str.lower().str.contains(term, na=False) |
                filtered_df['organism'].str.lower().str.contains(term, na=False)
            )
            search_mask &= term_mask
        filtered_df = filtered_df[search_mask]
    
    # Main content
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Publications", len(df))
    col2.metric("Filtered Publications", len(filtered_df))
    col3.metric("Research Topics", df['topic'].nunique())
    col4.metric("Organisms Studied", df['organism'].nunique())
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # Topic distribution
        topic_counts = filtered_df['topic'].value_counts()
        # Add count to labels
        topic_labels = [f"{topic} ({count})" for topic, count in topic_counts.items()]
        fig = px.pie(
            values=topic_counts.values,
            names=topic_labels,
            title="Research Topics Distribution"
        )
        fig.update_traces(textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Organism distribution
        organism_counts = filtered_df['organism'].value_counts().reset_index()
        organism_counts.columns = ['Organism', 'Count']
        # Add count to labels
        organism_counts['Label'] = organism_counts.apply(lambda x: f"{x['Organism']} ({x['Count']})", axis=1)
        fig = px.bar(
            data_frame=organism_counts,
            x='Label',
            y='Count',
            title="Publications by Organism"
        )
        fig.update_xaxes(tickangle=45)
        fig.update_layout(xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    
    # Publication browser
    st.subheader("📚 Publication Browser")
    
    for idx, row in filtered_df.iterrows():
        with st.expander(f"**{row['Title']}**"):
            st.write(f"**Topic:** {row['topic']}")
            st.write(f"**Organism:** {row['organism']}")
            st.markdown(f"[📄 Read Paper]({row['Link']})")
    
    # Research insights
    st.subheader("💡 Research Insights")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🎯 Most Studied Areas")
        top_topics = df['topic'].value_counts().head(3)
        for topic, count in top_topics.items():
            st.write(f"- **{topic}**: {count} publications")
    
    with col2:
        st.markdown("### 🔍 Research Gaps")
        gaps = [
            "Limited long-duration human studies",
            "Combined radiation + microgravity effects",
            "Psychological health in space"
        ]
        for gap in gaps:
            st.write(f"- {gap}")

if __name__ == "__main__":
    main()