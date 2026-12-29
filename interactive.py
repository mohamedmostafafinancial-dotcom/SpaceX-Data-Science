from pathlib import Path
import os,sys,json, math
import pandas as pd
P=Path(__file__).resolve().parent
if os.getenv('EXTRA_DEPS'):sys.path.append(os.getenv('EXTRA_DEPS'))
import folium
from folium.plugins import MarkerCluster, MousePosition
from folium.features import DivIcon
from dash import Dash,dcc,html,Input,Output
import plotly.express as px
import plotly.graph_objects as go
D=P/'data';R=P/'results';R.mkdir(exist_ok=True)
geo=pd.read_csv(D/'spacex_launch_geo.csv')
sites=geo.groupby(['Launch Site','Lat','Long'],as_index=False)['class'].agg(['sum','count']).reset_index()
m=folium.Map(location=[31,-100],zoom_start=4,tiles='OpenStreetMap')
cluster=MarkerCluster(name='Individual launch outcomes').add_to(m)
for _,r in geo.iterrows():
 color='green' if r['class']==1 else 'red'
 folium.Marker([r.Lat,r.Long],popup=f"{r['Launch Site']}: {'Landing success' if r['class']==1 else 'Not successful'}",icon=folium.Icon(color=color,icon='info-sign')).add_to(cluster)
for _,r in sites.iterrows():
 folium.CircleMarker([r.Lat,r.Long],radius=9,color='#114B74',fill=True,fill_opacity=.8,popup=f"{r['Launch Site']} | {int(r['sum'])}/{int(r['count'])} successes",tooltip=r['Launch Site']).add_to(m)
MousePosition().add_to(m);folium.LayerControl().add_to(m);m.save(str(R/'launch_sites_reference.html'))
# Distance demonstration uses IBM example coordinate (not verified closest coastline).
a=geo.loc[geo['Launch Site']=='CCAFS LC-40'].iloc[0];point=(28.56367,-80.57163)
def km(lat1,lon1,lat2,lon2):
 a,b,c,d=map(math.radians,(lat1,lon1,lat2,lon2));v=math.sin((c-a)/2)**2+math.cos(a)*math.cos(c)*math.sin((d-b)/2)**2
 return 6373*2*math.asin(math.sqrt(v))
distance=km(a.Lat,a.Long,*point)
local=folium.Map([a.Lat,a.Long],zoom_start=14,tiles='OpenStreetMap')
folium.Marker([a.Lat,a.Long],tooltip='CCAFS LC-40',icon=folium.Icon(color='blue')).add_to(local)
folium.Marker(point,tooltip='IBM example coastline coordinate (not verified closest)',icon=folium.Icon(color='orange')).add_to(local)
folium.PolyLine([[a.Lat,a.Long],point],color='#D9703F',weight=3,tooltip=f'{distance:.2f} km').add_to(local)
local.save(str(R/'proximity_reference.html'))
(R/'map_summary.json').write_text(json.dumps({'sites':sites.to_dict('records'),'markers':len(geo),'distance_example_km':distance,'origin':[float(a.Lat),float(a.Long)],'endpoint':list(point),'endpoint_qualification':'IBM example point, not verified closest coastline'},indent=2))
# A tested reference implementation of an independent dashboard, no claim of learner authorship.
df=pd.read_csv(D/'spacex_launch_dash.csv')
S='#167A72';B='#2467A0'
app=Dash(__name__)
app.title='SpaceX launch records | AI-assisted reference'
app.layout=html.Div([
 html.Div([html.H1('SpaceX launch records',style={'margin':'0','fontSize':'29px'}),html.P('IBM historical dashboard data | AI-assisted reference analysis',style={'margin':'5px 0 0','color':'#617381'})],style={'marginBottom':'20px'}),
 html.Label('Launch site'),dcc.Dropdown(id='site-dropdown',options=[{'label':'All sites','value':'ALL'}]+[{'label':s,'value':s} for s in sorted(df['Launch Site'].unique())],value='ALL',clearable=False),
 html.Div([dcc.Graph(id='success-pie-chart',config={'displayModeBar':False},style={'height':'320px'}),html.Div([html.Label('Payload mass (kg)'),dcc.RangeSlider(id='payload-slider',min=0,max=10000,step=250,value=[0,10000],marks={i:str(i) for i in range(0,10001,2500)}),dcc.Graph(id='success-payload-scatter-chart',config={'displayModeBar':False},style={'height':'350px'})],style={'padding':'8px 4px'})],style={'display':'grid','gridTemplateColumns':'42% 58%','gap':'12px','marginTop':'22px'})
],style={'maxWidth':'1200px','fontFamily':'Arial,sans-serif','color':'#142C44','padding':'26px','margin':'auto'})
def candidates(site):return df if site=='ALL' else df[df['Launch Site']==site]
@app.callback(Output('success-pie-chart','figure'),Input('site-dropdown','value'))
def pie(site):
 d=candidates(site)
 if site=='ALL':
  q=d[d['class']==1].groupby('Launch Site').size().reset_index(name='Successful')
  fig=px.pie(q,values='Successful',names='Launch Site',title='Successful landings by site',color_discrete_sequence=['#167A72','#2467A0','#DA9C3A','#775BA6'])
 else:
  q=d['class'].map({0:'Not successful',1:'Successful'}).value_counts().rename_axis('Outcome').reset_index(name='Count')
  fig=px.pie(q,values='Count',names='Outcome',title=f'Landing outcomes: {site}',color='Outcome',color_discrete_map={'Successful':'#167A72','Not successful':'#D9703F'})
 fig.update_layout(margin=dict(l=20,r=15,t=60,b=18),legend=dict(orientation='h',y=-.18));return fig
@app.callback(Output('success-payload-scatter-chart','figure'),Input('site-dropdown','value'),Input('payload-slider','value'))
def scatter(site,interval):
 d=candidates(site);d=d[d['Payload Mass (kg)'].between(*interval)]
 fig=px.scatter(d,x='Payload Mass (kg)',y='class',color='Booster Version Category',title=f'Payload and landing outcome: {site if site!="ALL" else "all sites"}',hover_data=['Launch Site'],color_discrete_sequence=['#167A72','#2467A0','#D9703F','#775BA6'])
 fig.update_yaxes(tickvals=[0,1],ticktext=['0 - no','1 - yes'],range=[-.2,1.2]);fig.update_layout(margin=dict(l=30,r=15,t=60,b=25),legend=dict(orientation='h',y=-.19));return fig
# Real function and HTTP callback endpoint checks.
client=app.server.test_client()
paths={x:client.get(x).status_code for x in ['/','/_dash-layout','/_dash-dependencies']}
assert all(v==200 for v in paths.values())
assert len(app.callback_map)==2
tests=[]
for site,interval in [('ALL',[0,10000]),('KSC LC-39A',[0,10000]),('KSC LC-39A',[1000,5000])]:
 pie_out=pie(site);sc_out=scatter(site,interval)
 expected=len(candidates(site)[candidates(site)['Payload Mass (kg)'].between(*interval)])
 n=sum(len(trace.x) for trace in sc_out.data);assert n==expected
 tests.append({'site':site,'range':interval,'scatter_points':n,'pie_values':[int(v) for v in pie_out.data[0].values],'pie_labels':list(pie_out.data[0].labels)})
(R/'dash_tests.json').write_text(json.dumps({'http':paths,'callbacks':len(app.callback_map),'filter_tests':tests},indent=2))
if __name__=='__main__':
 if '--serve' in sys.argv:app.run(host='127.0.0.1',port=8052,debug=False)
 else:print('Map rendered, dashboard callbacks tested.')
