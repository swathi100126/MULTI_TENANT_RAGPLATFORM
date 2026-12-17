import streamlit as st

from frontend.api_client import (
    create_organization,
    get_my_organizations
)


def render_dashboard():

    st.title("Organization Dashboard")

    access_token = st.session_state["access_token"]

    # Fetch existing organizations
    try:
        response = get_my_organizations(access_token)

        if response.status_code != 200:
            st.error(f"Could not load organizations: {response.text}")
            return

        data = response.json()
        organizations = data.get("organizations", [])

    except Exception as e:
        st.error(f"Connection error: {e}")
        return

    # Display existing organizations
    if organizations:

        st.success("Your organizations")

        organization_names = [
            org["name"] for org in organizations
        ]

        selected_name = st.selectbox(
            "Select Organization",
            organization_names,
            key="selected_organization"
        )

        selected_organization = next(
            org for org in organizations
            if org["name"] == selected_name
        )

        st.session_state["organization"] = selected_organization

        st.write("Organization ID:", selected_organization["id"])
        st.write("Organization Name:", selected_organization["name"])
        st.write(
            "Industry:",
            selected_organization.get("industry", "Not specified")
        )

    else:
        st.info("You have not created an organization yet.")

    # Create another organization
    st.divider()
    st.subheader("Create New Organization")

    with st.form(key="create_organization_form"):

        name = st.text_input("Organization Name")

        industry = st.selectbox(
            "Select Industry",
            [
                "Technology",
                "Healthcare",
                "Education",
                "Finance",
                "Real Estate",
                "Manufacturing",
                "Retail",
                "Other"
            ],
            key="new_organization_industry"
        )

        submitted = st.form_submit_button("Create Organization")

    if submitted:

        if not name.strip():
            st.warning("Please enter an organization name.")

        else:
            try:
                response = create_organization(
                    name.strip(),
                    industry,
                    access_token
                )

                if response.status_code in (200, 201):

                    organization = response.json().get("organization")

                    st.success("Organization created successfully!")

                    if organization:
                        st.session_state["organization"] = organization

                    st.rerun()

                else:
                    st.error(
                        f"Organization creation failed: {response.text}"
                    )

            except Exception as e:
                st.error(f"Connection error: {e}")