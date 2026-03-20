<xsl:stylesheet version="3.0"
  xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
  xmlns:xs="http://www.w3.org/2001/XMLSchema"
  xmlns:map="http://www.w3.org/2005/xpath-functions/map"
  xmlns:array="http://www.w3.org/2005/xpath-functions/array"
  xmlns:kmd="http://kurento.org/kmd"
  expand-text="yes">

<!-- ============================================================
     Named template: py-remote-class
     Generates a single remoteClass file.
     ============================================================ -->
<xsl:template name="py-remote-class">
  <xsl:param name="rc" as="map(*)"/>
  <xsl:param name="module_name" as="xs:string"/>
  <xsl:param name="module_version" as="xs:string"/>
  <xsl:param name="remote_names" as="xs:string*"/>
  <xsl:param name="enum_names" as="xs:string*"/>
  <xsl:param name="register_names" as="xs:string*"/>
  <xsl:param name="event_names" as="xs:string*"/>
  <xsl:param name="abstract_names" as="xs:string*"/>
  <xsl:param name="concrete_names" as="xs:string*"/>
  <xsl:param name="import_module_names" as="xs:string*"/>
  <xsl:param name="FILE_SEP" as="xs:string"/>

  <xsl:variable name="has_extends" select="map:contains($rc, 'extends') and string($rc?extends) != ''"/>
  <xsl:variable name="is_abstract" select="map:contains($rc, 'abstract') and $rc?abstract = true()"/>
  <xsl:variable name="has_constructor" select="map:contains($rc, 'constructor')"/>
  <xsl:variable name="has_methods" select="map:contains($rc, 'methods') and array:size($rc?methods) &gt; 0"/>
  <xsl:variable name="has_properties" select="map:contains($rc, 'properties') and array:size($rc?properties) &gt; 0"/>
  <xsl:variable name="has_events" select="map:contains($rc, 'events') and array:size($rc?events) &gt; 0"/>

  <!-- Determine file path: abstracts/ or top-level -->
  <xsl:variable name="file_prefix">
    <xsl:choose>
      <xsl:when test="$is_abstract">abstracts/{$rc?name}</xsl:when>
      <xsl:otherwise>{$rc?name}</xsl:otherwise>
    </xsl:choose>
  </xsl:variable>

  <xsl:text>###FILE:{$file_prefix}.py###&#xA;</xsl:text>
  <xsl:text># AUTO-GENERATED from {$module_name}.kmd.json — do not edit manually&#xA;</xsl:text>
  <xsl:text># Version: {$module_version}&#xA;</xsl:text>
  <xsl:text>from __future__ import annotations&#xA;&#xA;</xsl:text>
  <xsl:text>from typing import Any, Optional, TYPE_CHECKING&#xA;&#xA;</xsl:text>
  <xsl:text>if TYPE_CHECKING:&#xA;</xsl:text>
  <xsl:text>    from kurento.client import KurentoClient&#xA;</xsl:text>

  <!-- TYPE_CHECKING: remoteClass type hints (avoid circular imports) -->
  <xsl:variable name="rc_type_refs" as="xs:string*">
    <xsl:if test="$has_constructor">
      <xsl:for-each select="1 to array:size($rc?constructor?params)">
        <xsl:variable name="p" select="array:get($rc?constructor?params, .)"/>
        <xsl:variable name="base" select="kmd:base_type(string($p?type))"/>
        <xsl:if test="$base = $remote_names and $base != string($rc?name)">
          <xsl:value-of select="$base"/>
        </xsl:if>
      </xsl:for-each>
    </xsl:if>
    <xsl:if test="$has_methods">
      <xsl:for-each select="1 to array:size($rc?methods)">
        <xsl:variable name="meth" select="array:get($rc?methods, .)"/>
        <xsl:for-each select="1 to array:size($meth?params)">
          <xsl:variable name="p" select="array:get($meth?params, .)"/>
          <xsl:variable name="base" select="kmd:base_type(string($p?type))"/>
          <xsl:if test="$base = $remote_names and $base != string($rc?name)">
            <xsl:value-of select="$base"/>
          </xsl:if>
        </xsl:for-each>
      </xsl:for-each>
    </xsl:if>
    <xsl:if test="$has_properties">
      <xsl:for-each select="1 to array:size($rc?properties)">
        <xsl:variable name="prop" select="array:get($rc?properties, .)"/>
        <xsl:variable name="base" select="kmd:base_type(string($prop?type))"/>
        <xsl:if test="$base = $remote_names and $base != string($rc?name)">
          <xsl:value-of select="$base"/>
        </xsl:if>
      </xsl:for-each>
    </xsl:if>
  </xsl:variable>
  <xsl:for-each select="distinct-values($rc_type_refs)">
    <xsl:variable name="t" select="."/>
    <xsl:choose>
      <xsl:when test="$t = $abstract_names and $is_abstract">
        <xsl:text>    from .{$t} import {$t}&#xA;</xsl:text>
      </xsl:when>
      <xsl:when test="$t = $abstract_names">
        <xsl:text>    from .abstracts.{$t} import {$t}&#xA;</xsl:text>
      </xsl:when>
      <xsl:when test="$t = $concrete_names and $is_abstract">
        <xsl:text>    from ..{$t} import {$t}&#xA;</xsl:text>
      </xsl:when>
      <xsl:when test="$t = $concrete_names">
        <xsl:text>    from .{$t} import {$t}&#xA;</xsl:text>
      </xsl:when>
    </xsl:choose>
  </xsl:for-each>

  <!-- imports: base class -->
  <xsl:choose>
    <xsl:when test="$has_extends">
      <!-- parent is local remoteClass -->
      <xsl:variable name="parent" select="string($rc?extends)"/>
      <xsl:choose>
        <xsl:when test="$parent = $abstract_names">
          <!-- parent is abstract, in abstracts/ subdir -->
          <xsl:choose>
            <xsl:when test="$is_abstract">
              <!-- this file is also in abstracts/, so relative import is peer -->
              <xsl:text>&#xA;from .{$parent} import {$parent}&#xA;</xsl:text>
            </xsl:when>
            <xsl:otherwise>
              <xsl:text>&#xA;from .abstracts.{$parent} import {$parent}&#xA;</xsl:text>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:when>
        <xsl:when test="$parent = $concrete_names">
          <!-- parent is concrete, at top level -->
          <xsl:choose>
            <xsl:when test="$is_abstract">
              <xsl:text>&#xA;from ..{$parent} import {$parent}&#xA;</xsl:text>
            </xsl:when>
            <xsl:otherwise>
              <xsl:text>&#xA;from .{$parent} import {$parent}&#xA;</xsl:text>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:when>
        <xsl:otherwise>
          <!-- parent is from imported module -->
          <xsl:for-each select="$import_module_names[1]">
            <xsl:text>&#xA;from kurento.{.} import {$parent}  # noqa: E402&#xA;</xsl:text>
          </xsl:for-each>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:when>
    <xsl:otherwise>
      <!-- no extends -> inherits _MediaObjectBase -->
      <xsl:choose>
        <xsl:when test="$is_abstract">
          <xsl:text>&#xA;from .._MediaObjectBase import _MediaObjectBase&#xA;</xsl:text>
        </xsl:when>
        <xsl:otherwise>
          <xsl:text>&#xA;from ._MediaObjectBase import _MediaObjectBase&#xA;</xsl:text>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:otherwise>
  </xsl:choose>

  <!-- imports: types used in constructor params, method params, properties -->
  <xsl:variable name="all_types_needed" as="xs:string*">
    <!-- constructor params -->
    <xsl:if test="$has_constructor">
      <xsl:variable name="ctor_params" select="$rc?constructor?params"/>
      <xsl:for-each select="1 to array:size($ctor_params)">
        <xsl:variable name="p" select="array:get($ctor_params, .)"/>
        <xsl:variable name="base" select="kmd:base_type(string($p?type))"/>
        <xsl:if test="not(kmd:is_primitive($base)) and not(contains(string($p?type), '&lt;&gt;'))">
          <xsl:value-of select="$base"/>
        </xsl:if>
      </xsl:for-each>
    </xsl:if>
    <!-- method params and returns -->
    <xsl:if test="$has_methods">
      <xsl:for-each select="1 to array:size($rc?methods)">
        <xsl:variable name="meth" select="array:get($rc?methods, .)"/>
        <xsl:variable name="params" select="$meth?params"/>
        <xsl:for-each select="1 to array:size($params)">
          <xsl:variable name="p" select="array:get($params, .)"/>
          <xsl:variable name="base" select="kmd:base_type(string($p?type))"/>
          <xsl:if test="not(kmd:is_primitive($base)) and not(contains(string($p?type), '&lt;&gt;'))">
            <xsl:value-of select="$base"/>
          </xsl:if>
        </xsl:for-each>
        <xsl:if test="map:contains($meth, 'return')">
          <xsl:variable name="rt_base" select="kmd:base_type(string($meth?return?type))"/>
          <xsl:if test="not(kmd:is_primitive($rt_base)) and not(contains(string($meth?return?type), '&lt;&gt;'))">
            <xsl:value-of select="$rt_base"/>
          </xsl:if>
        </xsl:if>
      </xsl:for-each>
    </xsl:if>
    <!-- property types -->
    <xsl:if test="$has_properties">
      <xsl:for-each select="1 to array:size($rc?properties)">
        <xsl:variable name="prop" select="array:get($rc?properties, .)"/>
        <xsl:variable name="base" select="kmd:base_type(string($prop?type))"/>
        <xsl:if test="not(kmd:is_primitive($base)) and not(contains(string($prop?type), '&lt;&gt;'))">
          <xsl:value-of select="$base"/>
        </xsl:if>
      </xsl:for-each>
    </xsl:if>
  </xsl:variable>
  <xsl:variable name="unique_types" as="xs:string*" select="distinct-values($all_types_needed)"/>
  <xsl:for-each select="$unique_types">
    <xsl:variable name="t" select="."/>
    <xsl:choose>
      <xsl:when test="$t = $enum_names or $t = $register_names">
        <xsl:choose>
          <xsl:when test="$is_abstract">
            <xsl:text>from ..complexTypes.{$t} import {$t}&#xA;</xsl:text>
          </xsl:when>
          <xsl:otherwise>
            <xsl:text>from .complexTypes.{$t} import {$t}&#xA;</xsl:text>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$t = $remote_names">
        <!-- remoteClass references are TYPE_CHECKING only (avoid circular imports) -->
        <!-- skipped here — emitted in TYPE_CHECKING block above -->
      </xsl:when>
      <xsl:when test="$t = $event_names">
        <xsl:choose>
          <xsl:when test="$is_abstract">
            <xsl:text>from ..events.{$t} import {$t}&#xA;</xsl:text>
          </xsl:when>
          <xsl:otherwise>
            <xsl:text>from .events.{$t} import {$t}&#xA;</xsl:text>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:otherwise>
        <!-- from imported module -->
        <xsl:for-each select="$import_module_names[1]">
          <xsl:text>from kurento.{.} import {$t}  # noqa: E402&#xA;</xsl:text>
        </xsl:for-each>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:for-each>

  <xsl:text>&#xA;&#xA;</xsl:text>

  <!-- class declaration -->
  <xsl:choose>
    <xsl:when test="$has_extends">
      <xsl:text>class {$rc?name}({$rc?extends}):&#xA;</xsl:text>
    </xsl:when>
    <xsl:otherwise>
      <xsl:text>class {$rc?name}(_MediaObjectBase):&#xA;</xsl:text>
    </xsl:otherwise>
  </xsl:choose>

  <!-- docstring -->
  <xsl:variable name="doc" select="if (map:contains($rc, 'doc')) then string($rc?doc) else ''"/>
  <xsl:if test="$doc != ''">
    <xsl:value-of select="kmd:docstring($doc, '    ')"/>
  </xsl:if>

  <!-- abstract guard -->
  <xsl:if test="$is_abstract and $has_constructor">
    <xsl:text>    @classmethod&#xA;</xsl:text>
    <xsl:text>    async def create(cls, *args: Any, **kwargs: Any) -> None:&#xA;</xsl:text>
    <xsl:text>        """Cannot instantiate abstract class {$rc?name}."""&#xA;</xsl:text>
    <xsl:text>        raise TypeError(&quot;Cannot instantiate abstract class {$rc?name}&quot;)&#xA;&#xA;</xsl:text>
  </xsl:if>

  <!-- constructor (create factory method) — non-abstract only -->
  <xsl:if test="$has_constructor and not($is_abstract)">
    <xsl:variable name="ctor" select="$rc?constructor"/>
    <xsl:variable name="ctor_params" select="$ctor?params"/>

    <!-- create method signature -->
    <xsl:text>    @classmethod&#xA;</xsl:text>
    <xsl:text>    async def create(&#xA;</xsl:text>
    <xsl:text>        cls,&#xA;</xsl:text>
    <xsl:text>        client: "KurentoClient",&#xA;</xsl:text>

    <!-- required params -->
    <xsl:for-each select="1 to array:size($ctor_params)">
      <xsl:variable name="p" select="array:get($ctor_params, .)"/>
      <xsl:variable name="is_optional" select="map:contains($p, 'optional') and $p?optional = true()"/>
      <xsl:if test="not($is_optional)">
        <xsl:variable name="ptype" select="kmd:pytype(string($p?type))"/>
        <xsl:text>        {kmd:snake(string($p?name))}: {$ptype},&#xA;</xsl:text>
      </xsl:if>
    </xsl:for-each>
    <!-- optional params -->
    <xsl:for-each select="1 to array:size($ctor_params)">
      <xsl:variable name="p" select="array:get($ctor_params, .)"/>
      <xsl:variable name="is_optional" select="map:contains($p, 'optional') and $p?optional = true()"/>
      <xsl:if test="$is_optional">
        <xsl:variable name="ptype" select="kmd:pytype(string($p?type))"/>
        <xsl:variable name="has_default" select="map:contains($p, 'defaultValue')"/>
        <xsl:choose>
          <xsl:when test="$has_default">
            <xsl:text>        {kmd:snake(string($p?name))}: Optional[{$ptype}] = {kmd:pydefault($p?defaultValue)},&#xA;</xsl:text>
          </xsl:when>
          <xsl:otherwise>
            <xsl:text>        {kmd:snake(string($p?name))}: Optional[{$ptype}] = None,&#xA;</xsl:text>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:if>
    </xsl:for-each>

    <xsl:text>    ) -> "{$rc?name}":&#xA;</xsl:text>

    <!-- create docstring -->
    <xsl:variable name="ctor_doc" select="if (map:contains($ctor, 'doc')) then string($ctor?doc) else ''"/>
    <xsl:if test="$ctor_doc != ''">
      <xsl:value-of select="kmd:docstring($ctor_doc, '        ')"/>
    </xsl:if>

    <!-- constructor params dict -->
    <xsl:text>        constructor_params: dict[str, Any] = {{}}&#xA;</xsl:text>
    <xsl:for-each select="1 to array:size($ctor_params)">
      <xsl:variable name="p" select="array:get($ctor_params, .)"/>
      <xsl:variable name="is_optional" select="map:contains($p, 'optional') and $p?optional = true()"/>
      <xsl:variable name="snake_name" select="kmd:snake(string($p?name))"/>
      <xsl:variable name="orig_name" select="string($p?name)"/>
      <xsl:variable name="is_rc" select="kmd:is_remote_class(string($p?type), $remote_names)"/>
      <xsl:choose>
        <xsl:when test="$is_optional">
          <xsl:text>        if {$snake_name} is not None:&#xA;</xsl:text>
          <xsl:choose>
            <xsl:when test="$is_rc">
              <xsl:text>            constructor_params[&quot;{$orig_name}&quot;] = {$snake_name}._id&#xA;</xsl:text>
            </xsl:when>
            <xsl:otherwise>
              <xsl:text>            constructor_params[&quot;{$orig_name}&quot;] = {$snake_name}&#xA;</xsl:text>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:when>
        <xsl:otherwise>
          <xsl:choose>
            <xsl:when test="$is_rc">
              <xsl:text>        constructor_params[&quot;{$orig_name}&quot;] = {$snake_name}._id&#xA;</xsl:text>
            </xsl:when>
            <xsl:otherwise>
              <xsl:text>        constructor_params[&quot;{$orig_name}&quot;] = {$snake_name}&#xA;</xsl:text>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:for-each>
    <xsl:text>        obj_id = await client.create(&quot;{$rc?name}&quot;, constructor_params)&#xA;</xsl:text>
    <xsl:text>        return cls(client, obj_id)&#xA;&#xA;</xsl:text>
  </xsl:if>

  <!-- properties -> getter/setter methods -->
  <xsl:if test="$has_properties">
    <xsl:for-each select="1 to array:size($rc?properties)">
      <xsl:variable name="prop" select="array:get($rc?properties, .)"/>
      <xsl:variable name="prop_name" select="string($prop?name)"/>
      <xsl:variable name="prop_type" select="kmd:pytype(string($prop?type))"/>
      <xsl:variable name="is_final" select="map:contains($prop, 'final') and $prop?final = true()"/>
      <xsl:variable name="is_readonly" select="map:contains($prop, 'readOnly') and $prop?readOnly = true()"/>
      <xsl:variable name="getter_name" select="concat('get', upper-case(substring($prop_name, 1, 1)), substring($prop_name, 2))"/>
      <xsl:variable name="setter_name" select="concat('set', upper-case(substring($prop_name, 1, 1)), substring($prop_name, 2))"/>

      <!-- getter -->
      <xsl:text>    async def {kmd:snake($getter_name)}(self) -> {$prop_type}:&#xA;</xsl:text>
      <xsl:variable name="prop_doc" select="if (map:contains($prop, 'doc')) then string($prop?doc) else ''"/>
      <xsl:if test="$prop_doc != ''">
        <xsl:value-of select="kmd:docstring($prop_doc, '        ')"/>
      </xsl:if>
      <xsl:text>        return await self._client.invoke(self._id, &quot;{$getter_name}&quot;, {{}})&#xA;&#xA;</xsl:text>

      <!-- setter (not final/readOnly) -->
      <xsl:if test="not($is_final) and not($is_readonly)">
        <xsl:text>    async def {kmd:snake($setter_name)}(self, {kmd:snake($prop_name)}: {$prop_type}) -> None:&#xA;</xsl:text>
        <xsl:text>        await self._client.invoke(self._id, &quot;{$setter_name}&quot;, {{&quot;{$prop_name}&quot;: {kmd:snake($prop_name)}}})&#xA;&#xA;</xsl:text>
      </xsl:if>
    </xsl:for-each>
  </xsl:if>

  <!-- methods -->
  <xsl:if test="$has_methods">
    <xsl:for-each select="1 to array:size($rc?methods)">
      <xsl:variable name="meth" select="array:get($rc?methods, .)"/>
      <xsl:variable name="meth_name" select="string($meth?name)"/>
      <xsl:variable name="has_return" select="map:contains($meth, 'return')"/>
      <xsl:variable name="return_type" select="if ($has_return) then kmd:pytype(string($meth?return?type)) else 'None'"/>
      <xsl:variable name="params" select="$meth?params"/>

      <!-- method signature -->
      <xsl:text>    async def {kmd:snake($meth_name)}(&#xA;</xsl:text>
      <xsl:text>        self,&#xA;</xsl:text>

      <!-- required params -->
      <xsl:for-each select="1 to array:size($params)">
        <xsl:variable name="p" select="array:get($params, .)"/>
        <xsl:variable name="is_optional" select="map:contains($p, 'optional') and $p?optional = true()"/>
        <xsl:if test="not($is_optional)">
          <xsl:variable name="ptype" select="kmd:pytype(string($p?type))"/>
          <xsl:text>        {kmd:snake(string($p?name))}: {$ptype},&#xA;</xsl:text>
        </xsl:if>
      </xsl:for-each>
      <!-- optional params -->
      <xsl:for-each select="1 to array:size($params)">
        <xsl:variable name="p" select="array:get($params, .)"/>
        <xsl:variable name="is_optional" select="map:contains($p, 'optional') and $p?optional = true()"/>
        <xsl:if test="$is_optional">
          <xsl:variable name="ptype" select="kmd:pytype(string($p?type))"/>
          <xsl:variable name="has_default" select="map:contains($p, 'defaultValue')"/>
          <xsl:choose>
            <xsl:when test="$has_default">
              <xsl:text>        {kmd:snake(string($p?name))}: Optional[{$ptype}] = {kmd:pydefault($p?defaultValue)},&#xA;</xsl:text>
            </xsl:when>
            <xsl:otherwise>
              <xsl:text>        {kmd:snake(string($p?name))}: Optional[{$ptype}] = None,&#xA;</xsl:text>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </xsl:for-each>

      <xsl:text>    ) -> {$return_type}:&#xA;</xsl:text>

      <!-- method docstring -->
      <xsl:variable name="meth_doc" select="if (map:contains($meth, 'doc')) then string($meth?doc) else ''"/>
      <xsl:if test="$meth_doc != ''">
        <xsl:value-of select="kmd:docstring($meth_doc, '        ')"/>
      </xsl:if>

      <!-- params dict -->
      <xsl:choose>
        <xsl:when test="array:size($params) = 0">
          <xsl:text>        </xsl:text>
          <xsl:choose>
            <xsl:when test="$has_return and $return_type != 'None'">
              <xsl:text>return await self._client.invoke(self._id, &quot;{$meth_name}&quot;, {{}})&#xA;</xsl:text>
            </xsl:when>
            <xsl:otherwise>
              <xsl:text>await self._client.invoke(self._id, &quot;{$meth_name}&quot;, {{}})&#xA;</xsl:text>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:when>
        <xsl:otherwise>
          <xsl:text>        params: dict[str, Any] = {{}}&#xA;</xsl:text>
          <xsl:for-each select="1 to array:size($params)">
            <xsl:variable name="p" select="array:get($params, .)"/>
            <xsl:variable name="is_optional" select="map:contains($p, 'optional') and $p?optional = true()"/>
            <xsl:variable name="snake_name" select="kmd:snake(string($p?name))"/>
            <xsl:variable name="orig_name" select="string($p?name)"/>
            <xsl:variable name="is_rc" select="kmd:is_remote_class(string($p?type), $remote_names)"/>
            <xsl:choose>
              <xsl:when test="$is_optional">
                <xsl:text>        if {$snake_name} is not None:&#xA;</xsl:text>
                <xsl:choose>
                  <xsl:when test="$is_rc">
                    <xsl:text>            params[&quot;{$orig_name}&quot;] = {$snake_name}._id&#xA;</xsl:text>
                  </xsl:when>
                  <xsl:otherwise>
                    <xsl:text>            params[&quot;{$orig_name}&quot;] = {$snake_name}&#xA;</xsl:text>
                  </xsl:otherwise>
                </xsl:choose>
              </xsl:when>
              <xsl:otherwise>
                <xsl:choose>
                  <xsl:when test="$is_rc">
                    <xsl:text>        params[&quot;{$orig_name}&quot;] = {$snake_name}._id&#xA;</xsl:text>
                  </xsl:when>
                  <xsl:otherwise>
                    <xsl:text>        params[&quot;{$orig_name}&quot;] = {$snake_name}&#xA;</xsl:text>
                  </xsl:otherwise>
                </xsl:choose>
              </xsl:otherwise>
            </xsl:choose>
          </xsl:for-each>
          <xsl:text>        </xsl:text>
          <xsl:choose>
            <xsl:when test="$has_return and $return_type != 'None'">
              <xsl:text>return await self._client.invoke(self._id, &quot;{$meth_name}&quot;, params)&#xA;</xsl:text>
            </xsl:when>
            <xsl:otherwise>
              <xsl:text>await self._client.invoke(self._id, &quot;{$meth_name}&quot;, params)&#xA;</xsl:text>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:otherwise>
      </xsl:choose>

      <xsl:text>&#xA;</xsl:text>
    </xsl:for-each>
  </xsl:if>

  <!-- events -> subscribe/unsubscribe methods -->
  <xsl:if test="$has_events">
    <xsl:for-each select="1 to array:size($rc?events)">
      <xsl:variable name="evt_name" select="array:get($rc?events, .)"/>
      <xsl:variable name="snake_evt" select="kmd:snake(string($evt_name))"/>
      <xsl:text>    async def on_{$snake_evt}(self, handler: Any) -> str:&#xA;</xsl:text>
      <xsl:text>        """Subscribe to :class:`{$evt_name}` event.&#xA;&#xA;</xsl:text>
      <xsl:text>        :param handler: Callback invoked when the event fires.&#xA;</xsl:text>
      <xsl:text>        :returns: subscription_id for later unsubscription.&#xA;</xsl:text>
      <xsl:text>        """&#xA;</xsl:text>
      <xsl:text>        return await self._client.subscribe(self._id, &quot;{$evt_name}&quot;, handler)&#xA;&#xA;</xsl:text>
    </xsl:for-each>

    <xsl:text>    async def unsubscribe(self, subscription_id: str) -> None:&#xA;</xsl:text>
    <xsl:text>        """Unsubscribe from a previously subscribed event."""&#xA;</xsl:text>
    <xsl:text>        await self._client.unsubscribe(self._id, subscription_id)&#xA;&#xA;</xsl:text>
  </xsl:if>

  <!-- no members at all -> pass -->
  <xsl:variable name="has_any_member" select="($has_constructor and not($is_abstract)) or $has_properties or $has_methods or $has_events"/>
  <xsl:if test="not($has_any_member)">
    <xsl:text>    pass&#xA;</xsl:text>
  </xsl:if>

  <xsl:text>&#xA;</xsl:text>
  <xsl:value-of select="$FILE_SEP"/>
</xsl:template>

</xsl:stylesheet>
