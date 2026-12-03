
# Import python packages
import streamlit as st
import requests
import pandas as pd
from snowflake.snowpark.functions import col

# Write directly to the app
st.title(":cup_with_straw: Example Streamlit App :cup_with_straw:")
st.write(
    """Choose the fruits you want in your custom Smoothie!"""
)

name_on_order = st.text_input("Name on Smoothie:")
st.write("The name on your Smoothie will be:", name_on_order)

conn = st.connection("snowflake")
session = conn.session()

my_dataframe = session.table("smoothies.public.fruit_options").select(
    col("FRUIT_NAME"),
    col("SEARCH_ON")
).collect()

fruit_options = [row["FRUIT_NAME"] for row in my_dataframe]

ingredients = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_options,
    max_selections=5
)

if ingredients:
    st.write(ingredients)

    ingredients_string = ""
    fruit_data = []

    for fruit_chosen in ingredients:
        ingredients_string += fruit_chosen

        # Find the API search name for the selected fruit
        search_name = next(
            row["SEARCH_ON"]
            for row in my_dataframe
            if row["FRUIT_NAME"] == fruit_chosen
        )

        # Call the SmoothieFroot API
        smoothiefroot_response = requests.get(
            "https://my.smoothiefroot.com/api/fruit/" + search_name
        )

        fruit_data.append(smoothiefroot_response.json())

    # Create the SmoothieFroot DataFrame
    sf_df = pd.DataFrame(fruit_data)

    st.dataframe(data=sf_df, use_container_width=True)

    st.write(ingredients_string)

    my_insert_stmt = """ insert into smoothies.public.orders(ingredients, name_on_order)
                    values ('""" + ingredients_string + """', '""" + name_on_order + """')"""

    st.write(my_insert_stmt)

    submitted = st.button('Submit Order')

    if submitted:
        session.sql(my_insert_stmt).collect()
        st.success('Your Smoothie is ordered, ' + name_on_order + '!', icon="✅")
