import pandas as pd
import numpy as np
import re
import time
from bs4 import BeautifulSoup
import requests
print("------------------------------------------------------")

url = 'https://traveltriangle.com/tour-packages/india'
response = requests.get(url)
print(response)

# ------------------------------------------------------------

page_content = response.text

print("------------------------------------------------------")

soup = BeautifulSoup(page_content)
print("------------------------------------------------------")

name = soup.find_all("span",attrs = {"class":"fw9 m0 f16 pfc3"})
print("name")
print("------------------------------------------------------")

print("extarcting packages from the page")
names = []
for x in soup.find_all("span",attrs = {"class":"fw9 m0 f16 pfc3"}):
    names.append(x.text.strip() if x else np.nan)
for name in names:
    print(name)
percent = soup.find("span",attrs = {"class":"f12 fw4 pt2 pb2 pl8 pr8 radius20 pbc1 sfcw at_discount_label"})
print("scrapping the discounts from the web page")
dp = []
for x in soup.find_all("span",attrs = {"class":"f12 fw4 pt2 pb2 pl8 pr8 radius20 pbc1 sfcw at_discount_label"}):
    dp.append(x.text.strip() if x else np.nan)

for percent in dp:
    print(percent)
# -------------------------------------------------------------

print("scrapping the pages from the site")
Name=[]
stay=[]
location=[]
discount=[]
price=[]
original_price=[]
rating=[]
reviews=[]
packages=[]
links=[]
pagenum=[]

headers={"User-Agent":"Mozilla/5.0"}

for i in range(1,51):

    start_page=time.time()

    URL=f"https://traveltriangle.com/tour-packages/india?page={i}"
    page=requests.get(URL,headers=headers)

    soup=BeautifulSoup(page.text,"lxml")

    cards=soup.find_all("div",attrs={"class":"col-12 p8 pt0"})

    print("Page:",i,"Cards:",len(cards))

    for x in cards:

        name_tag=x.find("p",attrs={"class":"col-md-12 pl0 fw9 m0 f16 pfc3 at_packageName"})
        stay_tag=x.find("span",attrs={"class":"iblock sfc6"})
        location_tag=x.find("ul",attrs={"class":"clearfix package-cities-list at_packagecity_list"})
        discount_tag=x.find("span",attrs={"class":"f12 fw4 pt2 pb2 pl8 pr8 radius20 pbc1 sfcw at_discount_label"})
        price_tag=x.find("p",attrs={"class":"sfc3 m0 f20 fw9 priceVal at_newprice"})
        tags_tag=x.find("ul",attrs={"class":"package-tags at_package_tags"})
        original_tag=x.find("span",attrs={"class":re.compile("at_actualPrice|tdl")})
        link_tag=x.find("a",href=True)

        card_text=x.get_text(" ",strip=True)

        rating_match=re.search(r"\b[1-5](?:\.\d)?\b",card_text)

        Name.append(name_tag.get_text(strip=True) if name_tag else np.nan)
        stay.append(stay_tag.get_text(strip=True) if stay_tag else np.nan)
        location.append(location_tag.get_text(" ",strip=True) if location_tag else np.nan)
        discount.append(discount_tag.get_text(strip=True) if discount_tag else np.nan)
        price.append(price_tag.get_text(strip=True) if price_tag else np.nan)
        original_price.append(original_tag.get_text(strip=True) if original_tag else np.nan)

        rating.append(rating_match.group() if rating_match else np.nan)

        packages.append(tags_tag.get_text(" ",strip=True) if tags_tag else np.nan)
        links.append(("https://traveltriangle.com"+link_tag["href"]) if link_tag else np.nan)
        pagenum.append(i)

    print(f"Page {i} done in {time.time()-start_page:.2f} seconds")

print("--------------------------------------------------------------------------------------")

print("preparing the dataframe for raw-data")
df_raw=pd.DataFrame({
"Name":Name,
"Stay":stay,
"Location":location,
"Discount":discount,
"Discount_Price":price,
"Original_Price":original_price,
"Rating":rating,
"Packages":packages,
"Link":links,
"Page_Number":pagenum
})

print("in dataset consist of column, rows are ",df_raw.shape)

df_raw.to_csv("rawdata.csv",index = False) # preparing the rawdata to csv format

df = pd.read_csv("rawdata.csv") # reading the data from the rawdata

print("here the dataset consists of unwanted and some unwanted symbols in some col's & need to convert the datatypes for perfect analysis we need to clean that data")

df["Discount"] = df["Discount"].str.replace("% Off","", regex=False) #converting the numeric format
df["Discount"] = df["Discount"].astype(int)

df["Discount_Price"] = df["Discount_Price"].astype(str).str.extract(r"(\d[\d,]*)")[0]
df["Discount_Price"] = df["Discount_Price"].str.replace(",", "", regex=False).astype(int)

df["Original_Price"] = df["Original_Price"].astype(str).str.extract(r"(\d[\d,]*)")[0]
df["Original_Price"] = df["Original_Price"].str.replace(",", "", regex=False).astype(int)

df["Days"] = df["Stay"].str.extract(r"(\d+)D").astype(int)
df["Nights"] = df["Stay"].str.extract(r"(\d+)N").astype(int)

df["Rating"] = df["Rating"].astype(str).str.extract(r"([1-5](?:\.\d)?)")[0]
df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")

print("creating the new columns because in dataframes consists of some unwanted col's from that we need to extract info what we want")

df["Savings"] = df["Original_Price"] - df["Discount_Price"]

df["Savings_Percentage"] = (df["Savings"] / df["Original_Price"]) * 100
df["Savings_Percentage"] = df["Savings_Percentage"].round(2)

df["Location"] = df["Location"].str.replace(r"\(\d+D\)", "", regex=True).str.strip()


print("checking the columns ",df.columns)
print("after checking we are going to remove the unwanted col's fromthe dataframe")

df = df.drop(columns=['Name','Packages','Link','Page_Number'])

print("now the data is successfully cleaned & we are going to import as csv for analysis")

df.to_csv('cleaned.csv',index=False)
df = pd.read_csv('cleaned.csv')

print("checking is there any outliers")
numeric = ["Discount","Discount_Price","Original_Price","Rating","Days","Nights","Savings","Savings_Percentage"]

for col in numeric:

    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)

    IQR = Q3-Q1

    lower = Q1-1.5*IQR
    upper = Q3+1.5*IQR

    outliers = df[(df[col]<lower)|(df[col]>upper)]

    print(col, ":", len(outliers), "outliers")


# ----------------------------------------------------------------

import matplotlib.pyplot as plt
import seaborn as sns

print("making the visual's")

numeric = ["Discount","Discount_Price","Original_Price","Rating","Days","Nights","Savings","Savings_Percentage"]
plt.figure(figsize=(14,10))
for i, col in enumerate(numeric,1):
    plt.subplot(3,3,i)
    sns.boxplot(x=df[col])
    plt.title(col)
plt.tight_layout()
plt.show()

print("uni-variante analysis")

import warnings
warnings.filterwarnings("ignore")
import plotly.express as px

print("Categorical")

plt.figure(figsize=(14,10))

plt.subplot(2,2,1)
sns.countplot(x="Rating", data=df, palette="viridis")
plt.title("Distribution of Package Ratings")

plt.subplot(2,2,2)
sns.countplot(x="Days", data=df, palette="magma")
plt.title("Distribution of Trip Duration (Days)")

plt.subplot(2,2,3)
sns.countplot(x="Discount", data=df, palette="coolwarm")
plt.title("Discount Percentage Distribution")

plt.subplot(2,2,4)
df["Location"].value_counts().head(10).plot(kind="bar", color="skyblue")
plt.title("Top 10 Locations by Number of Packages")

plt.suptitle("Univariate Categorical Variables", fontsize=16)
plt.tight_layout()
plt.show()


print("Numerical")

plt.figure(figsize=(14,10))

plt.subplot(2,2,1)
sns.histplot(df["Discount_Price"], bins=30, kde=True, color="royalblue")
plt.title("Distribution of Discount Price")

plt.subplot(2,2,2)
sns.histplot(df["Original_Price"], bins=30, kde=True, color="green")
plt.title("Distribution of Original Price")

plt.subplot(2,2,3)
sns.histplot(df["Savings"], bins=30, kde=True, color="orange")
plt.title("Distribution of Savings")

plt.subplot(2,2,4)
sns.histplot(df["Savings_Percentage"], bins=30, kde=True, color="purple")
plt.title("Distribution of Savings Percentage")

plt.suptitle("Univariate Histogram Analysis", fontsize=16)
plt.tight_layout()
plt.show()

print("-------------------------------------------------------------")
print("BI-Variante")

plt.figure(figsize=(14,5))

plt.subplot(1,2,1)
sns.barplot(
    x="Days",
    y="Discount_Price",
    hue="Rating",
    palette="viridis",
    data=df
)
plt.title("Average Discount Price by Trip Duration")

plt.subplot(1,2,2)
sns.barplot(
    x="Discount",
    y="Savings",
    hue="Days",
    palette="coolwarm",
    data=df
)
plt.title("Average Savings by Discount Percentage")

plt.tight_layout()
plt.show()

cols = ["Discount_Price","Original_Price","Savings","Savings_Percentage","Days"]
sns.pairplot(
    df[cols + ["Rating"]],
    hue="Rating",
    diag_kind="kde",
    palette="Set2",
    plot_kws={"alpha":0.6, "s":35},
    height=2.2
)
plt.suptitle("Pair Plot of Travel Package Features (Hue = Rating)", y=1.02)
plt.show()

numeric_cols = ["Discount", "Discount_Price", "Original_Price",
                "Rating", "Days", "Nights", "Savings", "Savings_Percentage"]
corr = df[numeric_cols].corr()
plt.figure(figsize=(6,5))
sns.heatmap(
    corr,
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    linewidths=1
)
plt.title("Correlation Heatmap of Travel Package Features")
plt.show()


print("multivariate")

fig = px.scatter_3d(
    df,
    x="Original_Price",
    y="Discount_Price",
    z="Savings",
    color="Rating",
    size="Days",
    hover_data=["Location"],
    title="3D Multivariate Travel Package Analysis"
)
fig.show()

top_locations = df["Location"].value_counts().head(8)
fig = px.pie(
    values=top_locations.values,
    names=top_locations.index,
    title="Top Travel Locations Distribution",
    hole=0.4
)
fig.show()


